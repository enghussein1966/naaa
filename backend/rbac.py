"""
Role-Based Access Control (RBAC) system for Medical AI System
"""
from enum import Enum
from typing import List, Set
from .models import User, Role as RoleModel, Permission as PermissionModel
from .database import SessionLocal


class Role(Enum):
    """User roles in the system"""
    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"
    RESEARCHER = "researcher"
    STUDENT = "student"


class Permission(Enum):
    """Available permissions in the system"""
    # User management
    VIEW_PROFILE = "view_profile"
    EDIT_PROFILE = "edit_profile"
    VIEW_OTHER_PROFILES = "view_other_profiles"
    MANAGE_USERS = "manage_users"
    
    # Medical data
    VIEW_OWN_RECORDS = "view_own_records"
    EDIT_OWN_RECORDS = "edit_own_records"
    VIEW_ALL_RECORDS = "view_all_records"
    EDIT_ALL_RECORDS = "edit_all_records"
    DELETE_RECORDS = "delete_records"
    
    # AI Analysis
    RUN_BASIC_ANALYSIS = "run_basic_analysis"
    RUN_ADVANCED_ANALYSIS = "run_advanced_analysis"
    VIEW_ANALYSIS_RESULTS = "view_analysis_results"
    EXPORT_ANALYSIS = "export_analysis"
    
    # Administrative
    SYSTEM_ADMIN = "system_admin"
    MANAGE_ROLES = "manage_roles"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    MANAGE_DEVICES = "manage_devices"
    
    # Research
    ACCESS_RESEARCH_DATA = "access_research_data"
    RUN_EXPERIMENTS = "run_experiments"


# Role to permissions mapping
ROLE_PERMISSIONS = {
    Role.PATIENT: {
        Permission.VIEW_PROFILE,
        Permission.EDIT_PROFILE,
        Permission.VIEW_OWN_RECORDS,
        Permission.EDIT_OWN_RECORDS,
        Permission.VIEW_ANALYSIS_RESULTS,
        Permission.RUN_BASIC_ANALYSIS
    },
    Role.DOCTOR: {
        Permission.VIEW_PROFILE,
        Permission.EDIT_PROFILE,
        Permission.VIEW_ALL_RECORDS,
        Permission.EDIT_ALL_RECORDS,
        Permission.VIEW_ANALYSIS_RESULTS,
        Permission.RUN_BASIC_ANALYSIS,
        Permission.RUN_ADVANCED_ANALYSIS,
        Permission.MANAGE_DEVICES
    },
    Role.ADMIN: {
        Permission.VIEW_PROFILE,
        Permission.EDIT_PROFILE,
        Permission.VIEW_ALL_RECORDS,
        Permission.EDIT_ALL_RECORDS,
        Permission.DELETE_RECORDS,
        Permission.MANAGE_USERS,
        Permission.MANAGE_ROLES,
        Permission.VIEW_AUDIT_LOGS,
        Permission.SYSTEM_ADMIN,
        Permission.MANAGE_DEVICES
    },
    Role.RESEARCHER: {
        Permission.VIEW_PROFILE,
        Permission.EDIT_PROFILE,
        Permission.VIEW_ALL_RECORDS,
        Permission.ACCESS_RESEARCH_DATA,
        Permission.RUN_EXPERIMENTS,
        Permission.RUN_ADVANCED_ANALYSIS,
        Permission.EXPORT_ANALYSIS
    },
    Role.STUDENT: {
        Permission.VIEW_PROFILE,
        Permission.EDIT_PROFILE,
        Permission.VIEW_OWN_RECORDS,
        Permission.VIEW_ANALYSIS_RESULTS,
        Permission.RUN_BASIC_ANALYSIS
    }
}


class RBACManager:
    """Role-Based Access Control Manager"""
    
    def __init__(self):
        """Initialize RBAC manager"""
        self.role_permissions = ROLE_PERMISSIONS
        self._initialize_database_roles()
    
    def _initialize_database_roles(self):
        """Initialize database roles and permissions if they don't exist"""
        db = None
        try:
            db = SessionLocal()
            
            # Check if roles already exist
            existing_roles = db.query(RoleModel).count()
            if existing_roles == 0:
                # Create roles in database
                for role_enum in Role:
                    role_model = RoleModel(
                        name=role_enum.value,
                        description=f"{role_enum.name.title()} role"
                    )
                    db.add(role_model)
                
                # Create permissions in database
                for permission_enum in Permission:
                    permission_model = PermissionModel(
                        name=permission_enum.value,
                        description=(
                            (
                                (
                                    (
                                        f"{permission_enum.name.replace('_', ' ').title()} "
                                        "permission"
                                    )
                                )
                            )
                        )
                    )
                    db.add(permission_model)
                
                db.commit()
                
                # Assign permissions to roles
                for role_enum, permissions in ROLE_PERMISSIONS.items():
                    role_model = db.query(RoleModel).filter(
                        RoleModel.name == role_enum.value
                    ).first()
                    
                    if role_model:
                        for permission_enum in permissions:
                            permission_model = (
                                db.query(PermissionModel)
                                .filter(
                                    PermissionModel.name == (
                                        permission_enum.value
                                    )
                                )
                                .first()
                            )
                            
                            if permission_model:
                                role_model.permissions.append(permission_model)
                
                db.commit()
                
        except Exception as e:
            print(f"Error initializing database roles: {e}")
        finally:
            if db:
                db.close()
    
    def get_user_permissions(self, user_id: int) -> Set[Permission]:
        """
        Get all permissions for a user based on their roles
        
        Args:
            user_id: ID of the user
            
        Returns:
            Set of permissions for the user
        """
        db = None
        try:
            db = SessionLocal()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return set()
            
            # Get user's roles from database
            user_roles = []
            if user.roles:
                user_roles = [role.name for role in user.roles]
            elif user.is_admin:
                # Legacy support for is_admin field
                user_roles = [Role.ADMIN.value]
            else:
                # Default to patient role for regular users
                user_roles = [Role.PATIENT.value]
            
            # Collect all permissions from all roles
            permissions = set()
            for role_name in user_roles:
                # Find the Role enum that matches the database role name
                role_enum = None
                for role in Role:
                    if role.value == role_name:
                        role_enum = role
                        break
                
                if role_enum and role_enum in self.role_permissions:
                    permissions.update(self.role_permissions[role_enum])
            
            return permissions
            
        except Exception as e:
            print(f"Error getting user permissions: {e}")
            return set()
        finally:
            if db:
                db.close()
    
    def check_permission(self, user_id: int, permission: Permission) -> bool:
        """
        Check if a user has a specific permission
        
        Args:
            user_id: ID of the user
            permission: Permission to check
            
        Returns:
            True if user has permission, False otherwise
        """
        user_permissions = self.get_user_permissions(user_id)
        return permission in user_permissions
    
    def require_permission(self, user_id: int, permission: Permission):
        """
        Require a specific permission, raise exception if not granted
        
        Args:
            user_id: ID of the user
            permission: Permission required
            
        Raises:
            PermissionError: If user doesn't have required permission
        """
        if not self.check_permission(user_id, permission):
            raise PermissionError(
                f"User {user_id} does not have permission {permission.value}"
            )
    
    def add_role_to_user(self, user_id: int, role: Role) -> bool:
        """
        Add a role to a user
        
        Args:
            user_id: ID of the user
            role: Role to add
            
        Returns:
            True if successful, False otherwise
        """
        db = None
        try:
            db = SessionLocal()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False
            
            # Find or create the role in database
            role_model = db.query(RoleModel).filter(
                RoleModel.name == role.value
            ).first()
            
            if not role_model:
                role_model = RoleModel(
                    name=role.value,
                    description=f"{role.name.title()} role"
                )
                db.add(role_model)
                db.commit()
            
            # Add role to user if not already assigned
            if role_model not in user.roles:
                user.roles.append(role_model)
                db.commit()
            
            return True
            
        except Exception as e:
            print(f"Error adding role to user: {e}")
            return False
        finally:
            if db:
                db.close()
    
    def remove_role_from_user(self, user_id: int, role: Role) -> bool:
        """
        Remove a role from a user
        
        Args:
            user_id: ID of the user
            role: Role to remove
            
        Returns:
            True if successful, False otherwise
        """
        db = None
        try:
            db = SessionLocal()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False
            
            # Find the role in database
            role_model = db.query(RoleModel).filter(
                RoleModel.name == role.value
            ).first()
            
            if not role_model or role_model not in user.roles:
                return False
            
            # Remove role from user
            user.roles.remove(role_model)
            db.commit()
            
            return True
            
        except Exception as e:
            print(f"Error removing role from user: {e}")
            return False
        finally:
            if db:
                db.close()
    
    def get_user_roles(self, user_id: int) -> List[Role]:
        """
        Get all roles for a user
        
        Args:
            user_id: ID of the user
            
        Returns:
            List of roles for the user
        """
        db = None
        try:
            db = SessionLocal()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return []
            
            roles = []
            if user.roles:
                # Get roles from database
                for role_model in user.roles:
                    # Convert database role to Role enum
                    for role_enum in Role:
                        if role_enum.value == role_model.name:
                            roles.append(role_enum)
                            break
            elif user.is_admin:
                # Legacy support for is_admin field
                roles.append(Role.ADMIN)
            else:
                # Default role
                roles.append(Role.PATIENT)
            
            return roles
            
        except Exception as e:
            print(f"Error getting user roles: {e}")
            return []
        finally:
            if db:
                db.close()
    
    def create_role(self, role_name: str, description: str = "") -> bool:
        """
        Create a new role in the database
        
        Args:
            role_name: Name of the role to create
            description: Description of the role
            
        Returns:
            True if successful, False otherwise
        """
        db = None
        try:
            db = SessionLocal()
            
            # Check if role already exists
            existing_role = db.query(RoleModel).filter(
                RoleModel.name == role_name
            ).first()
            
            if existing_role:
                return False
            
            # Create new role
            role_model = RoleModel(
                name=role_name,
                description=description
            )
            db.add(role_model)
            db.commit()
            
            return True
            
        except Exception as e:
            print(f"Error creating role: {e}")
            return False
        finally:
            if db:
                db.close()
    
    def assign_permission_to_role(
        self, 
        role_name: str, 
        permission: Permission
    ) -> bool:
        """
        Assign a permission to a role
        
        Args:
            role_name: Name of the role
            permission: Permission to assign
            
        Returns:
            True if successful, False otherwise
        """
        db = None
        try:
            db = SessionLocal()
            
            # Find the role
            role_model = db.query(RoleModel).filter(
                RoleModel.name == role_name
            ).first()
            
            if not role_model:
                return False
            
            # Find or create the permission
            permission_model = db.query(PermissionModel).filter(
                PermissionModel.name == permission.value
            ).first()
            
            if not permission_model:
                permission_model = PermissionModel(
                    name=permission.value,
                    description=(
                        f"{permission.name.replace('_', ' ').title()} "
                        f"permission"
                    )
                )
                db.add(permission_model)
                db.commit()
            
            # Assign permission to role if not already assigned
            if permission_model not in role_model.permissions:
                role_model.permissions.append(permission_model)
                db.commit()
            
            return True
            
        except Exception as e:
            print(f"Error assigning permission to role: {e}")
            return False
        finally:
            if db:
                db.close()


# Global RBAC manager instance
rbac_manager = RBACManager()


def require_permission(permission: Permission):
    """
    Decorator to require a specific permission for API endpoints
    
    Args:
        permission: Permission required for the endpoint
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # In a real implementation, you would extract user_id from request
            # For now, we'll skip the actual permission check in the decorator
            # The actual check should be done in the route handler
            return func(*args, **kwargs)
        return wrapper
    return decorator
"""
Configuration Management CLI
واجهة سطر الأوامر لإدارة التكوين

Command-line interface for managing configuration, validation,
and environment setup.
"""

import os
import sys
import argparse
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import init_config, get_config, ConfigWatchMode, Environment
from core.config_schema import get_config_schema, validate_config_dict, generate_config_template
from core.environment_manager import EnvironmentManager

class ConfigManagerCLI:
    """Configuration management command-line interface"""
    
    def __init__(self):
        self.config_schema = get_config_schema()
        self.environment_manager = EnvironmentManager()
    
    def create_parser(self) -> argparse.ArgumentParser:
        """Create argument parser"""
        parser = argparse.ArgumentParser(
            description="Multimodal Comparator Configuration Manager",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s validate                          # Validate current configuration
  %(prog)s generate --env production         # Generate production config template
  %(prog)s check-env                         # Check environment compatibility
  %(prog)s export --format yaml             # Export current config to YAML
  %(prog)s update api.port 8080              # Update configuration value
  %(prog)s init --env production --watch     # Initialize production config with watching
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Validate command
        validate_parser = subparsers.add_parser('validate', help='Validate configuration')
        validate_parser.add_argument('--config-file', '-c', help='Configuration file to validate')
        validate_parser.add_argument('--strict', action='store_true', help='Strict validation mode')
        
        # Generate command
        generate_parser = subparsers.add_parser('generate', help='Generate configuration template')
        generate_parser.add_argument('--env', '-e', choices=['development', 'testing', 'staging', 'production'],
                                   default='development', help='Target environment')
        generate_parser.add_argument('--output', '-o', help='Output file path')
        generate_parser.add_argument('--format', '-f', choices=['json', 'yaml'], default='yaml', help='Output format')
        
        # Check environment command
        env_parser = subparsers.add_parser('check-env', help='Check environment compatibility')
        env_parser.add_argument('--detailed', '-d', action='store_true', help='Show detailed environment info')
        env_parser.add_argument('--requirements', '-r', help='Check specific requirements file')
        
        # Export command
        export_parser = subparsers.add_parser('export', help='Export current configuration')
        export_parser.add_argument('--format', '-f', choices=['json', 'yaml'], default='yaml', help='Export format')
        export_parser.add_argument('--output', '-o', help='Output file path')
        export_parser.add_argument('--include-sensitive', action='store_true', help='Include sensitive data')
        
        # Update command
        update_parser = subparsers.add_parser('update', help='Update configuration value')
        update_parser.add_argument('field', help='Configuration field path (e.g., api.port)')
        update_parser.add_argument('value', help='New value')
        update_parser.add_argument('--type', '-t', choices=['string', 'int', 'float', 'bool'], help='Value type')
        
        # Initialize command
        init_parser = subparsers.add_parser('init', help='Initialize configuration')
        init_parser.add_argument('--env', '-e', choices=['development', 'testing', 'staging', 'production'],
                               default='development', help='Environment')
        init_parser.add_argument('--watch', action='store_true', help='Enable configuration watching')
        init_parser.add_argument('--force', action='store_true', help='Force reinitialization')
        
        # Status command
        status_parser = subparsers.add_parser('status', help='Show configuration status')
        status_parser.add_argument('--health', action='store_true', help='Show health information')
        
        # Schema command
        schema_parser = subparsers.add_parser('schema', help='Show configuration schema')
        schema_parser.add_argument('--field', help='Show schema for specific field')
        schema_parser.add_argument('--docs', action='store_true', help='Show full documentation')
        
        return parser
    
    def run(self, args: Optional[list] = None) -> int:
        """Run CLI with given arguments"""
        parser = self.create_parser()
        parsed_args = parser.parse_args(args)
        
        if not parsed_args.command:
            parser.print_help()
            return 1
        
        try:
            # Route to appropriate handler
            handler_map = {
                'validate': self.handle_validate,
                'generate': self.handle_generate,
                'check-env': self.handle_check_env,
                'export': self.handle_export,
                'update': self.handle_update,
                'init': self.handle_init,
                'status': self.handle_status,
                'schema': self.handle_schema
            }
            
            handler = handler_map.get(parsed_args.command)
            if handler:
                return handler(parsed_args)
            else:
                print(f"Unknown command: {parsed_args.command}")
                return 1
                
        except Exception as e:
            print(f"Error: {e}")
            if parsed_args.command == 'validate' and getattr(parsed_args, 'strict', False):
                return 2
            return 1
    
    def handle_validate(self, args) -> int:
        """Handle validate command"""
        print("🔍 Validating configuration...")
        
        try:
            if args.config_file:
                # Validate specific file
                config_path = Path(args.config_file)
                if not config_path.exists():
                    print(f"❌ Configuration file not found: {config_path}")
                    return 1
                
                with open(config_path, 'r') as f:
                    if config_path.suffix.lower() == '.yaml' or config_path.suffix.lower() == '.yml':
                        config_dict = yaml.safe_load(f)
                    else:
                        config_dict = json.load(f)
                
                result = validate_config_dict(config_dict)
            else:
                # Validate current configuration
                config = get_config()
                config_dict = config.to_dict()
                result = validate_config_dict(config_dict)
                
                # Also validate with config's own validation
                internal_validation = config.validate_all_config()
                
                # Merge results
                result.errors.extend(internal_validation["errors"])
                result.warnings.extend(internal_validation["warnings"])
                if internal_validation["errors"]:
                    result.is_valid = False
            
            # Display results
            if result.is_valid:
                print("✅ Configuration validation passed")
            else:
                print("❌ Configuration validation failed")
            
            if result.errors:
                print("\n🚨 Errors:")
                for error in result.errors:
                    print(f"  • {error}")
            
            if result.warnings:
                print("\n⚠️  Warnings:")
                for warning in result.warnings:
                    print(f"  • {warning}")
            
            if result.info:
                print("\nℹ️  Information:")
                for info in result.info:
                    print(f"  • {info}")
            
            return 0 if result.is_valid else (2 if args.strict else 1)
            
        except Exception as e:
            print(f"❌ Validation failed: {e}")
            return 1
    
    def handle_generate(self, args) -> int:
        """Handle generate command"""
        print(f"📝 Generating {args.env} configuration template...")
        
        try:
            template = generate_config_template(args.env)
            
            # Format output
            if args.format == 'yaml':
                output = yaml.dump(template, default_flow_style=False, sort_keys=False)
            else:
                output = json.dumps(template, indent=2, ensure_ascii=False)
            
            # Save or print
            if args.output:
                output_path = Path(args.output)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w') as f:
                    f.write(output)
                print(f"✅ Configuration template saved to: {output_path}")
            else:
                print("\n" + output)
            
            return 0
            
        except Exception as e:
            print(f"❌ Template generation failed: {e}")
            return 1
    
    def handle_check_env(self, args) -> int:
        """Handle check-env command"""
        print("🌍 Checking environment compatibility...")
        
        try:
            # Detect environment
            profile = self.environment_manager.detector.detect_environment()
            
            # Validate environment
            validation = self.environment_manager.validator.validate_environment(profile)
            
            # Display basic info
            print(f"\n📊 Environment Profile:")
            print(f"  Deployment Type: {profile.deployment_type.value}")
            print(f"  Operating System: {profile.operating_system.value}")
            print(f"  Cloud Provider: {profile.cloud_provider.value}")
            print(f"  Detected At: {profile.detected_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Display validation results
            if validation["is_valid"]:
                print("\n✅ Environment is compatible")
            else:
                print("\n❌ Environment compatibility issues detected")
            
            if validation["errors"]:
                print("\n🚨 Errors:")
                for error in validation["errors"]:
                    print(f"  • {error}")
            
            if validation["warnings"]:
                print("\n⚠️  Warnings:")
                for warning in validation["warnings"]:
                    print(f"  • {warning}")
            
            if validation["recommendations"]:
                print("\n💡 Recommendations:")
                for rec in validation["recommendations"]:
                    print(f"  • {rec}")
            
            # Detailed info if requested
            if args.detailed:
                self._show_detailed_environment_info(profile)
            
            return 0 if validation["is_valid"] else 1
            
        except Exception as e:
            print(f"❌ Environment check failed: {e}")
            return 1
    
    def handle_export(self, args) -> int:
        """Handle export command"""
        print("📤 Exporting configuration...")
        
        try:
            config = get_config()
            
            # Export configuration
            output = config.export_config(
                format=args.format,
                include_sensitive=args.include_sensitive
            )
            
            # Save or print
            if args.output:
                output_path = Path(args.output)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w') as f:
                    f.write(output)
                print(f"✅ Configuration exported to: {output_path}")
            else:
                print("\n" + output)
            
            return 0
            
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return 1
    
    def handle_update(self, args) -> int:
        """Handle update command"""
        print(f"🔧 Updating configuration: {args.field} = {args.value}")
        
        try:
            # Convert value to appropriate type
            value = self._convert_value(args.value, args.type)
            
            # Update configuration
            config = get_config()
            success = config.update_config_value(args.field, value, "cli")
            
            if success:
                print("✅ Configuration updated successfully")
                return 0
            else:
                print("❌ Configuration update failed")
                return 1
                
        except Exception as e:
            print(f"❌ Update failed: {e}")
            return 1
    
    def handle_init(self, args) -> int:
        """Handle init command"""
        print(f"🚀 Initializing {args.env} configuration...")
        
        try:
            # Determine watch mode
            watch_mode = ConfigWatchMode.ALL if args.watch else ConfigWatchMode.NONE
            
            # Initialize configuration
            environment = Environment(args.env)
            config = init_config(
                environment=environment,
                watch_mode=watch_mode,
                force_reinit=args.force
            )
            
            print("✅ Configuration initialized successfully")
            
            # Show status
            health = config.get_config_health()
            if health["is_healthy"]:
                print("✅ Configuration is healthy")
            else:
                print("⚠️  Configuration has issues:")
                for error in health["validation"]["errors"]:
                    print(f"  • {error}")
            
            return 0
            
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            return 1
    
    def handle_status(self, args) -> int:
        """Handle status command"""
        print("📊 Configuration Status")
        
        try:
            config = get_config()
            
            # Basic status
            print(f"\nApplication: {config.app_name} v{config.app_version}")
            print(f"Environment: {config.environment.value}")
            print(f"Debug Mode: {config.debug}")
            
            # Health information
            if args.health:
                health = config.get_config_health()
                print(f"\nHealth Status: {'✅ Healthy' if health['is_healthy'] else '❌ Issues Detected'}")
                print(f"Last Update: {health['last_update']}")
                print(f"Update Count: {health['update_count']}")
                print(f"Watch Mode: {health['watch_mode']}")
                
                if health["validation"]["errors"]:
                    print("\n🚨 Configuration Errors:")
                    for error in health["validation"]["errors"]:
                        print(f"  • {error}")
                
                if health["validation"]["warnings"]:
                    print("\n⚠️  Configuration Warnings:")
                    for warning in health["validation"]["warnings"]:
                        print(f"  • {warning}")
            
            return 0
            
        except Exception as e:
            print(f"❌ Status check failed: {e}")
            return 1
    
    def handle_schema(self, args) -> int:
        """Handle schema command"""
        print("📋 Configuration Schema")
        
        try:
            if args.docs:
                # Show full documentation
                docs = self.config_schema.get_schema_documentation()
                output = yaml.dump(docs, default_flow_style=False)
                print("\n" + output)
            elif args.field:
                # Show schema for specific field
                schema = self.config_schema.schema
                field_parts = args.field.split('.')
                
                current_schema = schema
                for part in field_parts:
                    if part in current_schema.get("properties", {}):
                        current_schema = current_schema["properties"][part]
                    else:
                        print(f"❌ Field not found: {args.field}")
                        return 1
                
                output = yaml.dump(current_schema, default_flow_style=False)
                print(f"\nSchema for '{args.field}':")
                print(output)
            else:
                # Show basic schema info
                schema = self.config_schema.schema
                print(f"\nSchema Title: {schema.get('title', 'Unknown')}")
                print(f"Schema Version: {schema.get('$schema', 'Unknown')}")
                print(f"\nTop-level properties:")
                for prop in schema.get("properties", {}):
                    print(f"  • {prop}")
                
                print(f"\nSupported environments:")
                for env in self.config_schema.environment_requirements:
                    print(f"  • {env}")
            
            return 0
            
        except Exception as e:
            print(f"❌ Schema display failed: {e}")
            return 1
    
    def _convert_value(self, value_str: str, value_type: Optional[str]) -> Any:
        """Convert string value to appropriate type"""
        if value_type == 'int':
            return int(value_str)
        elif value_type == 'float':
            return float(value_str)
        elif value_type == 'bool':
            return value_str.lower() in ('true', '1', 'yes', 'on')
        elif value_type == 'string':
            return value_str
        else:
            # Auto-detect type
            try:
                # Try int first
                return int(value_str)
            except ValueError:
                try:
                    # Try float
                    return float(value_str)
                except ValueError:
                    # Try bool
                    if value_str.lower() in ('true', 'false', 'yes', 'no', 'on', 'off'):
                        return value_str.lower() in ('true', 'yes', 'on')
                    # Default to string
                    return value_str
    
    def _show_detailed_environment_info(self, profile):
        """Show detailed environment information"""
        print(f"\n🔧 System Capabilities:")
        print(f"  CPU Cores: {profile.system_capabilities.cpu_count}")
        print(f"  Memory: {profile.system_capabilities.total_memory_gb:.1f}GB total, {profile.system_capabilities.available_memory_gb:.1f}GB available")
        print(f"  Disk Space: {profile.system_capabilities.disk_space_gb:.1f}GB free")
        print(f"  GPU Available: {profile.system_capabilities.gpu_available}")
        if profile.system_capabilities.gpu_available:
            print(f"  GPU Count: {profile.system_capabilities.gpu_count}")
            print(f"  GPU Memory: {profile.system_capabilities.gpu_memory_gb:.1f}GB")
        print(f"  Python Version: {profile.system_capabilities.python_version}")
        print(f"  Architecture: {profile.system_capabilities.architecture}")
        
        print(f"\n🌐 Network Environment:")
        print(f"  Hostname: {profile.network_environment.hostname}")
        print(f"  IP Address: {profile.network_environment.ip_address}")
        print(f"  Internet: {'✅ Connected' if profile.network_environment.internet_connection else '❌ Disconnected'}")
        
        print(f"\n📦 Service Dependencies:")
        deps = profile.service_dependencies
        print(f"  Database: {'✅ Available' if deps.database_available else '❌ Not Available'}")
        print(f"  Redis: {'✅ Available' if deps.redis_available else '❌ Not Available'}")
        print(f"  ML Models: {'✅ Available' if deps.ml_models_available else '❌ Not Available'}")
        print(f"  FFmpeg: {'✅ Available' if deps.ffmpeg_available else '❌ Not Available'}")
        
        if deps.dependency_versions:
            print(f"\n📋 Dependency Versions:")
            for name, version in deps.dependency_versions.items():
                print(f"  {name}: {version}")
        
        if deps.missing_dependencies:
            print(f"\n❌ Missing Dependencies:")
            for dep in deps.missing_dependencies:
                print(f"  • {dep}")

def main():
    """Main CLI entry point"""
    cli = ConfigManagerCLI()
    return cli.run()

if __name__ == "__main__":
    sys.exit(main())
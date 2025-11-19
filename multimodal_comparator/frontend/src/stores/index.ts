// Export all stores from a single entry point
export { useAuthStore } from './authStore'
export { useUIStore } from './uiStore'
export { useFileStore } from './fileStore'

// Re-import for selectors
import { useAuthStore } from './authStore'
import { useUIStore } from './uiStore'
import { useFileStore } from './fileStore'

// Common selectors
export const useIsAuthenticated = () => useAuthStore(state => state.isAuthenticated)
export const useCurrentUser = () => useAuthStore(state => state.user)
export const useTheme = () => useUIStore(state => state.theme)
export const useNotifications = () => useUIStore(state => state.notifications)
export const useSelectedFiles = () => useFileStore(state => state.selectedFiles)
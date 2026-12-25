
import { ref } from 'vue'

const isAuthenticated = ref(false)
const isCheckingAuth = ref(true)
const currentUser = ref(null)

export function useAuth() {
  async function checkAuth() {
    try {
      const response = await fetch('/api/v1/auth/me', {
        credentials: 'include'
      })

      if (!response.ok) {
        isAuthenticated.value = false
        currentUser.value = null
        return
      }

      currentUser.value = await response.json()
      isAuthenticated.value = true
    } catch {
      isAuthenticated.value = false
      currentUser.value = null
    } finally {
      isCheckingAuth.value = false
    }
  }

  async function logout() {
    const response = await fetch('/api/v1/auth/logout', {
      method: 'POST',
      credentials: 'include'
    })

    if (!response.ok) {
      throw new Error('Logout failed')
    }

    isAuthenticated.value = false
    currentUser.value = null
  }

  return {
    isAuthenticated,
    isCheckingAuth,
    currentUser,
    checkAuth,
    logout
  }
}

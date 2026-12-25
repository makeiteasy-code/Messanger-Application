<script setup>
    import { ref } from 'vue'
    import { useRouter } from 'vue-router'

    const router = useRouter()

    const currentPassword = ref('')
    const newPassword = ref('')
    const confirmPassword = ref('')
    const error = ref('')
    const success = ref('')
    const loading = ref(false)

    async function changePassword() {
        error.value = ''
        success.value = ''

        if (newPassword.value !== confirmPassword.value) {
            error.value = 'New passwords do not match'
            return
        }

        if (newPassword.value.length < 8) {
            error.value = 'Password must be at least 8 characters'
            return
        }

        loading.value = true

        try {
            const response = await fetch('/api/v1/auth/change-password', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({
                    current_password: currentPassword.value,
                    new_password: newPassword.value
                })
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.detail || 'Password change failed')
            }

            success.value = 'Password changed successfully'

            currentPassword.value = ''
            newPassword.value = ''
            confirmPassword.value = ''
        } catch (err) {
            error.value = err.message
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div>
        <h1>Change Password</h1>

        <form @submit.prevent="changePassword">
            <input v-model="currentPassword" type="password" placeholder="Current password" required />

            <input v-model="newPassword" type="password" placeholder="New password" minlength="8" required />

            <input v-model="confirmPassword" type="password" placeholder="Confirm new password" minlength="8"
                required />

            <p v-if="error" style="color: red">{{ error }}</p>
            <p v-if="success" style="color: green">{{ success }}</p>

            <button type="submit" :disabled="loading">
                {{ loading ? 'Changing...' : 'Change Password' }}
            </button>
        </form>

        <button @click="router.push('/records')">
            Back to Records
        </button>
    </div>
</template>
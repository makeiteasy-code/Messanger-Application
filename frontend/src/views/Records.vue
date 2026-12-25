<script setup>
    import { useRouter } from 'vue-router'
    import { useAuth } from '../stores/auth'

    const router = useRouter()
    const auth = useAuth()

    async function handleLogout() {
        try {
            await auth.logout()
            router.push('/login')
        } catch (error) {
            alert(error.message)
        }
    }
</script>

<template>
    <div>
        <h1>My Records</h1>

        <p v-if="auth.currentUser.value">
            Welcome, {{ auth.currentUser.value.username }}
        </p>

        <button @click="handleLogout">
            Logout
        </button>
    </div>
</template>
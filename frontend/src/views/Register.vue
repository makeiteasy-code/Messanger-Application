<script setup>
    import { ref } from 'vue'
    import { useRouter } from 'vue-router'

    const router = useRouter()

    const username = ref('')
    const email = ref('')
    const password = ref('')
    const error = ref('')
    const loading = ref(false)

    const register = async () => {
        error.value = ''
        loading.value = true

        try {
            const response = await fetch('/api/v1/auth/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({
                    username: username.value,
                    email: email.value,
                    password: password.value
                })
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.detail || 'Registration failed')
            }

            alert('Account created successfully! Please log in.')
            router.push('/login')
        } catch (err) {
            error.value = err.message || 'Unable to connect to server'
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div class="login-container">
        <div class="login-card">
            <h1>Create Account</h1>
            <p class="subtitle">Join Messenger today</p>

            <form @submit.prevent="register">
                <div class="form-group">
                    <label>Username</label>
                    <input v-model="username" type="text" placeholder="Choose a username" required />
                </div>

                <div class="form-group">
                    <label>Email Address</label>
                    <input v-model="email" type="email" placeholder="Enter your email" required />
                </div>

                <div class="form-group">
                    <label>Password</label>
                    <input v-model="password" type="password" placeholder="Create a password" minlength="8" required />
                </div>

                <p v-if="error" class="error">{{ error }}</p>

                <button type="submit" :disabled="loading">
                    {{ loading ? 'Creating account...' : 'Register' }}
                </button>
            </form>

            <p class="register-link">
                Already have an account?
                <router-link to="/login">Login here</router-link>
            </p>
        </div>
    </div>
</template>
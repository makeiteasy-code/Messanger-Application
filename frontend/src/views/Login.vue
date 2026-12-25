<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'

const router = useRouter()
const auth = useAuth()
const identifier = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const login = async () => {
    error.value = ''
    loading.value = true

    try {
        const response = await fetch('/api/v1/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({
                identifier: identifier.value,   
                password: password.value
            })
        })
        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.detail || 'Login failed')
        }

        await auth.checkAuth()
        router.push('/records')
    }catch (err) {
        error.value = err.message || 'Unable to connect to server'
    }finally {
        loading.value = false
    }
}
</script>

<template>
    <div class="login-container">
        <div class="login-card">
            <h1>Welcome Back</h1>
            <p class="subtitle">Sign in to your Messenger account</p>

            <form @submit.prevent="login">
                <div class="form-group">
                    <label>Email or Username</label>
                    <input v-model="identifier" type="text" placeholder="Enter your email or username" required />
                </div>

                <div class="form-group">
                <label>Password</label>
                <input v-model="password" type="password" placeholder="Enter your password" required />
                </div>

                <p v-if="error" class="error">{{ error }}</p>

                <button type="submit" :disabled="loading">
                {{ loading ? 'Signing in...' : 'Login' }}
                </button>
            </form>

            <p class="register-link">
                Don't have an account?
                <router-link to="/register">Register here</router-link>
            </p>
        </div>
    </div>
</template>

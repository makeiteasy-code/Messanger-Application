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
            router.push('/dashboard')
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

            <div class="brand">
                <div class="brand-icon">M</div>
                <h2>Messenger</h2>
            </div>

            <div class="heading">
                <p class="eyebrow">WELCOME BACK</p>
                <h1>Sign in to your account</h1>
                <p class="subtitle">
                    Connect securely with the people who matter.
                </p>
            </div>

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
                    {{ loading ? 'Signing in...' : 'Sign In' }}
                    <span v-if="!loading">→</span>
                </button>
            </form>

            <div class="divider">
                <span></span>
                <p>NEW TO MESSENGER?</p>
                <span></span>
            </div>

            <p class="register-link">
                Don't have an account?
                <router-link to="/register">Create account</router-link>
            </p>

            <p class="footer-text">
                Secure communication. Simple connection.
            </p>

        </div>
    </div>
</template>

<style scoped>
    .login-container {
        min-height: 100vh;
        background:
            radial-gradient(ellipse at 50% 0%, #3b1014 0%, transparent 45%),
            #080808;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 25px;
        font-family: Inter, Arial, sans-serif;
        color: #f5f5f5;
    }

    .login-card {
        width: 100%;
        max-width: 440px;
        background: #111111;
        border: 1px solid #302020;
        border-radius: 18px;
        padding: 42px;
        box-shadow: 0 25px 80px #0009;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 42px;
    }

    .brand-icon {
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, #f02d35, #a30c15);
        border-radius: 12px;
        font-size: 22px;
        font-weight: 800;
        color: white;
    }

    .brand h2 {
        font-size: 22px;
        margin: 0;
        letter-spacing: -0.8px;
    }

    .heading {
        margin-bottom: 30px;
    }

    .eyebrow {
        color: #f0444b;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 2.5px;
    }

    .heading h1 {
        font-size: 27px;
        letter-spacing: -0.8px;
        margin: 12px 0;
    }

    .subtitle {
        color: #888;
        font-size: 13px;
        line-height: 1.6;
    }

    .form-group {
        margin-bottom: 21px;
    }

    .form-group label {
        display: block;
        margin-bottom: 9px;
        font-size: 13px;
        font-weight: 600;
        color: #ddd;
    }

    .form-group input {
        width: 100%;
        box-sizing: border-box;
        padding: 14px;
        background: #1b1b1b;
        border: 1px solid #383838;
        border-radius: 9px;
        outline: none;
        color: white;
        font-size: 13px;
        transition: 0.2s;
    }

    .form-group input::placeholder {
        color: #686868;
    }

    .form-group input:focus {
        border-color: #e32630;
        box-shadow: 0 0 0 3px #e3263020;
    }

    button {
        width: 100%;
        padding: 15px;
        margin-top: 8px;
        background: linear-gradient(110deg, #e32630, #a90d17);
        border: none;
        border-radius: 9px;
        color: white;
        font-weight: bold;
        font-size: 14px;
        cursor: pointer;
        transition: 0.2s;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
    }

    button:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 7px 22px #e3263038;
    }

    button:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .error {
        background: #351416;
        border: 1px solid #70272c;
        color: #ff777d;
        padding: 11px;
        border-radius: 8px;
        font-size: 12px;
    }

    .divider {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 30px 0 22px;
    }

    .divider span {
        height: 1px;
        flex: 1;
        background: #303030;
    }

    .divider p {
        color: #777;
        font-size: 9px;
        letter-spacing: 1px;
    }

    .register-link {
        text-align: center;
        font-size: 12px;
        color: #999;
    }

    .register-link a {
        color: #ff454d;
        text-decoration: none;
        font-weight: bold;
    }

    .register-link a:hover {
        text-decoration: underline;
    }

    .footer-text {
        text-align: center;
        color: #555;
        font-size: 10px;
        margin-top: 35px;
    }

    @media (max-width: 480px) {
        .login-card {
            padding: 28px 22px;
        }

        .heading h1 {
            font-size: 23px;
        }
    }
</style>
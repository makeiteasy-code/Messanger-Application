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
    <div class="register-container">
        <div class="register-card">
            <div class="brand">
                <div class="brand-icon">M</div>
                <span>Messenger</span>
            </div>

            <div class="heading">
                <h1>Create Account</h1>
                <p>Join Messenger and get started.</p>
            </div>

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
                    <small>Use at least 8 characters.</small>
                </div>

                <p v-if="error" class="error">{{ error }}</p>

                <button type="submit" :disabled="loading">
                    {{ loading ? 'Creating account...' : 'Create Account' }}
                </button>
            </form>

            <p class="login-link">
                Already have an account?
                <router-link to="/login">Login</router-link>
            </p>
        </div>
    </div>
</template>

<style scoped>
    .register-container {
        min-height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 30px 20px;
        background:
            radial-gradient(circle at 50% 0%, rgba(215, 25, 32, 0.13), transparent 45%),
            #080808;
        color: #F5F5F5;
    }

    .register-card {
        width: 100%;
        max-width: 440px;
        padding: 42px;
        background: #171717;
        border: 1px solid #303030;
        border-radius: 16px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.45);
    }

    .brand {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 11px;
        margin-bottom: 35px;
        font-size: 21px;
        font-weight: 700;
        letter-spacing: 0.3px;
    }

    .brand-icon {
        width: 38px;
        height: 38px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        background: linear-gradient(135deg, #F02B35, #A80D16);
        color: white;
        font-size: 22px;
        font-weight: 800;
    }

    .heading {
        text-align: center;
        margin-bottom: 30px;
    }

    .heading h1 {
        margin: 0 0 9px;
        font-size: 28px;
        font-weight: 700;
    }

    .heading p {
        margin: 0;
        color: #999999;
        font-size: 14px;
    }

    .form-group {
        margin-bottom: 21px;
    }

    .form-group label {
        display: block;
        margin-bottom: 9px;
        color: #E5E5E5;
        font-size: 13px;
        font-weight: 600;
    }

    .form-group input {
        width: 100%;
        box-sizing: border-box;
        padding: 13px 14px;
        border: 1px solid #383838;
        border-radius: 8px;
        outline: none;
        background: #101010;
        color: #F5F5F5;
        font-size: 14px;
        transition: border-color 0.2s, box-shadow 0.2s;
    }

    .form-group input::placeholder {
        color: #666666;
    }

    .form-group input:focus {
        border-color: #D71920;
        box-shadow: 0 0 0 3px rgba(215, 25, 32, 0.13);
    }

    .form-group small {
        display: block;
        margin-top: 7px;
        color: #777777;
        font-size: 12px;
    }

    .error {
        padding: 11px 13px;
        border: 1px solid rgba(215, 25, 32, 0.4);
        border-radius: 7px;
        background: rgba(215, 25, 32, 0.1);
        color: #FF777D;
        font-size: 13px;
    }

    button {
        width: 100%;
        margin-top: 8px;
        padding: 14px;
        border: none;
        border-radius: 8px;
        background: #D71920;
        color: white;
        font-size: 14px;
        font-weight: 700;
        cursor: pointer;
        transition: background 0.2s, transform 0.2s;
    }

    button:hover:not(:disabled) {
        background: #B9141B;
        transform: translateY(-1px);
    }

    button:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .login-link {
        margin: 27px 0 0;
        text-align: center;
        color: #999999;
        font-size: 13px;
    }

    .login-link a {
        margin-left: 4px;
        color: #F0444B;
        font-weight: 600;
        text-decoration: none;
    }

    .login-link a:hover {
        color: #FF7379;
    }

    @media (max-width: 480px) {
        .register-card {
            padding: 30px 23px;
        }

        .heading h1 {
            font-size: 25px;
        }
    }
</style>
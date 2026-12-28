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
            error.value = err.message || 'Unable to connect to server'
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div class="password-container">
        <div class="password-card">

            <div class="brand">
                <div class="brand-icon">M</div>
                <span>Messenger</span>
            </div>

            <div class="heading">
                <div class="security-icon">✦</div>
                <h1>Change Password</h1>
                <p>Keep your account secure with a strong password.</p>
            </div>

            <form @submit.prevent="changePassword">

                <div class="form-group">
                    <label>Current Password</label>
                    <input v-model="currentPassword" type="password" placeholder="Enter current password" required />
                </div>

                <div class="form-group">
                    <label>New Password</label>
                    <input v-model="newPassword" type="password" placeholder="Enter new password" minlength="8"
                        required />
                    <small>Must be at least 8 characters.</small>
                </div>

                <div class="form-group">
                    <label>Confirm New Password</label>
                    <input v-model="confirmPassword" type="password" placeholder="Confirm new password" minlength="8"
                        required />
                </div>

                <p v-if="error" class="message error">{{ error }}</p>
                <p v-if="success" class="message success">{{ success }}</p>

                <button type="submit" :disabled="loading">
                    {{ loading ? 'Changing Password...' : 'Update Password' }}
                </button>

            </form>

            <button class="back-button" @click="router.push('/Dashboard')">
                ← Back to Dashboard
            </button>

        </div>
    </div>
</template>

<style scoped>
    .password-container {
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

    .password-card {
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
        margin-bottom: 32px;
        font-size: 21px;
        font-weight: 700;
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

    .security-icon {
        width: 48px;
        height: 48px;
        margin: 0 auto 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        background: rgba(215, 25, 32, 0.13);
        color: #F0444B;
        font-size: 25px;
    }

    .heading h1 {
        margin: 0 0 9px;
        font-size: 26px;
    }

    .heading p {
        margin: 0;
        color: #999;
        font-size: 13px;
        line-height: 1.6;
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
        color: #666;
    }

    .form-group input:focus {
        border-color: #D71920;
        box-shadow: 0 0 0 3px rgba(215, 25, 32, 0.13);
    }

    .form-group small {
        display: block;
        margin-top: 7px;
        color: #777;
        font-size: 12px;
    }

    .message {
        padding: 11px 13px;
        border-radius: 7px;
        font-size: 13px;
    }

    .error {
        border: 1px solid rgba(215, 25, 32, 0.4);
        background: rgba(215, 25, 32, 0.1);
        color: #FF777D;
    }

    .success {
        border: 1px solid rgba(50, 180, 100, 0.4);
        background: rgba(50, 180, 100, 0.1);
        color: #70D99B;
    }

    button {
        width: 100%;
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

    .back-button {
        margin-top: 13px;
        background: transparent;
        border: 1px solid #383838;
        color: #BBBBBB;
    }

    .back-button:hover {
        background: #222;
        color: white;
    }

    @media (max-width: 480px) {
        .password-card {
            padding: 30px 23px;
        }
    }
</style>
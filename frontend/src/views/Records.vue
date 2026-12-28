<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useAuth } from '../stores/auth'

    const router = useRouter()
    const auth = useAuth()

    const records = ref([])
    const title = ref('')
    const content = ref('')
    const error = ref('')
    const loading = ref(false)
    const saving = ref(false)

    async function fetchRecords() {
        loading.value = true
        error.value = ''

        try {
            const response = await fetch('/api/v1/records', {
                credentials: 'include'
            })

            if (!response.ok) {
                throw new Error('Failed to load records')
            }

            const data = await response.json()
            records.value = data.records || []
        } catch (err) {
            error.value = err.message
        } finally {
            loading.value = false
        }
    }

    async function createRecord() {
        error.value = ''

        if (!title.value.trim() || !content.value.trim()) {
            error.value = 'Please fill in both fields'
            return
        }

        saving.value = true

        try {
            const response = await fetch('/api/v1/records', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({
                    title: title.value,
                    content: content.value
                })
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to create record')
            }

            title.value = ''
            content.value = ''

            await fetchRecords()
        } catch (err) {
            error.value = err.message
        } finally {
            saving.value = false
        }
    }

    async function handleLogout() {
        try {
            await auth.logout()
            router.push('/login')
        } catch (err) {
            error.value = err.message
        }
    }

    onMounted(fetchRecords)
</script>

<template>
    <div class="records-layout">

        <aside class="sidebar">
            <div class="brand">
                <div class="brand-icon">M</div>
                <span>Messenger</span>
            </div>

            <div class="nav-section">
                <p class="nav-label">MENU</p>

                <button class="nav-item" @click="router.push('/dashboard')">
                    <span>⌂</span> Dashboard
                </button>

                <button class="nav-item" disabled>
                    <span>▤</span> Chats
                    <small>Soon</small>
                </button>

                <button class="nav-item" disabled>
                    <span>♧</span> Contacts
                    <small>Soon</small>
                </button>

                <button class="nav-item active">
                    <span>▣</span> Records
                </button>

                <button class="nav-item" @click="router.push('/change-password')">
                    <span>⚙</span> Change Password
                </button>
            </div>

            <div class="sidebar-bottom">
                <div class="profile">
                    <div class="avatar">
                        {{ auth.currentUser.value?.username?.charAt(0).toUpperCase() || 'U' }}
                    </div>

                    <div class="profile-info">
                        <strong>{{ auth.currentUser.value?.username || 'User' }}</strong>
                        <span>Online</span>
                    </div>
                </div>

                <button class="logout-button" @click="handleLogout">
                    ↪ Logout
                </button>
            </div>
        </aside>

        <main class="main-content">

            <header class="topbar">
                <div>
                    <p class="eyebrow">YOUR WORKSPACE</p>
                    <h1>My Records</h1>
                </div>

                <button class="dashboard-button" @click="router.push('/dashboard')">
                    ← Dashboard
                </button>
            </header>

            <section class="welcome-section">
                <div>
                    <h2>Your Personal Records</h2>
                    <p>Create and manage your saved information in one place.</p>
                </div>

                <div class="record-count">
                    <span>{{ records.length }}</span>
                    <small>Total Records</small>
                </div>
            </section>

            <div class="content-grid">

                <section class="panel create-panel">
                    <div class="panel-heading">
                        <div>
                            <span class="panel-icon">＋</span>
                            <h2>Create New Record</h2>
                        </div>
                        <p>Add something new to your collection.</p>
                    </div>

                    <form @submit.prevent="createRecord">
                        <div class="form-group">
                            <label>Record Title</label>
                            <input v-model="title" type="text" placeholder="Enter a title" required />
                        </div>

                        <div class="form-group">
                            <label>Record Content</label>
                            <textarea v-model="content" placeholder="Write your record here..." rows="6"
                                required></textarea>
                        </div>

                        <p v-if="error" class="error">{{ error }}</p>

                        <button class="create-button" type="submit" :disabled="saving">
                            {{ saving ? 'Saving...' : '＋ Create Record' }}
                        </button>
                    </form>
                </section>

                <section class="panel records-panel">
                    <div class="records-heading">
                        <div>
                            <h2>Your Records</h2>
                            <p>All your saved records.</p>
                        </div>

                        <button class="refresh-button" @click="fetchRecords" :disabled="loading">
                            ↻ Refresh
                        </button>
                    </div>

                    <div v-if="loading" class="empty-state">
                        <p>Loading your records...</p>
                    </div>

                    <div v-else-if="records.length === 0" class="empty-state">
                        <div class="empty-icon">▤</div>
                        <h3>No records yet</h3>
                        <p>Create your first record using the form.</p>
                    </div>

                    <div v-else class="record-list">
                        <article v-for="record in records" :key="record.id" class="record-card">
                            <div class="record-icon">▣</div>

                            <div class="record-details">
                                <h3>{{ record.title }}</h3>
                                <p>{{ record.content }}</p>
                            </div>
                        </article>
                    </div>
                </section>

            </div>

        </main>
    </div>
</template>

<style scoped>
    .records-layout {
        min-height: 100vh;
        display: flex;
        background: #080808;
        color: #F5F5F5;
    }

    .sidebar {
        width: 255px;
        min-height: 100vh;
        box-sizing: border-box;
        padding: 28px 18px;
        display: flex;
        flex-direction: column;
        background: #111;
        border-right: 1px solid #292929;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 0 10px;
        margin-bottom: 55px;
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
        font-size: 22px;
        font-weight: 800;
    }

    .nav-label {
        padding-left: 11px;
        margin-bottom: 13px;
        color: #666;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.5px;
    }

    .nav-item {
        width: 100%;
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 13px 12px;
        margin-bottom: 6px;
        border: none;
        border-radius: 8px;
        background: transparent;
        color: #999;
        text-align: left;
        font-size: 13px;
        cursor: pointer;
    }

    .nav-item span {
        width: 20px;
        font-size: 17px;
        text-align: center;
    }

    .nav-item:hover:not(:disabled),
    .nav-item.active {
        background: rgba(215, 25, 32, 0.13);
        color: #F0444B;
    }

    .nav-item:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }

    .nav-item small {
        margin-left: auto;
        font-size: 10px;
    }

    .sidebar-bottom {
        margin-top: auto;
        padding-top: 20px;
        border-top: 1px solid #292929;
    }

    .profile {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 10px 5px 18px;
    }

    .avatar {
        width: 37px;
        height: 37px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        background: #54171B;
        color: #FF7379;
        font-weight: 700;
    }

    .profile-info {
        display: flex;
        flex-direction: column;
        gap: 4px;
    }

    .profile-info strong {
        font-size: 12px;
    }

    .profile-info span {
        color: #65C98C;
        font-size: 11px;
    }

    .logout-button {
        width: 100%;
        padding: 12px;
        border: 1px solid #393939;
        border-radius: 8px;
        background: transparent;
        color: #CCC;
        cursor: pointer;
    }

    .logout-button:hover {
        border-color: #D71920;
        color: #F0444B;
    }

    .main-content {
        flex: 1;
        min-width: 0;
        padding: 38px 45px;
    }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 15px;
        margin-bottom: 35px;
    }

    .eyebrow {
        margin: 0 0 7px;
        color: #D71920;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .topbar h1 {
        margin: 0;
        font-size: 28px;
    }

    .dashboard-button {
        padding: 11px 17px;
        border: 1px solid #393939;
        border-radius: 8px;
        background: #171717;
        color: #EEE;
        cursor: pointer;
    }

    .dashboard-button:hover {
        border-color: #D71920;
    }

    .welcome-section {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        padding: 25px 28px;
        margin-bottom: 27px;
        border: 1px solid #382020;
        border-radius: 12px;
        background: linear-gradient(110deg, #211112, #171717 65%);
    }

    .welcome-section h2 {
        margin: 0 0 9px;
        font-size: 20px;
    }

    .welcome-section p,
    .panel-heading>p,
    .records-heading p {
        margin: 0;
        color: #888;
        font-size: 13px;
    }

    .record-count {
        min-width: 100px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 4px;
    }

    .record-count span {
        color: #F0444B;
        font-size: 28px;
        font-weight: 700;
    }

    .record-count small {
        color: #999;
        font-size: 11px;
    }

    .content-grid {
        display: grid;
        grid-template-columns: minmax(280px, 0.9fr) minmax(320px, 1.1fr);
        gap: 22px;
        align-items: start;
    }

    .panel {
        padding: 25px;
        border: 1px solid #303030;
        border-radius: 12px;
        background: #141414;
    }

    .panel-heading {
        margin-bottom: 25px;
    }

    .panel-heading>div {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 9px;
    }

    .panel-icon {
        color: #F0444B;
        font-size: 22px;
    }

    .panel h2 {
        margin: 0;
        font-size: 17px;
    }

    .form-group {
        margin-bottom: 19px;
    }

    .form-group label {
        display: block;
        margin-bottom: 9px;
        color: #DDD;
        font-size: 12px;
        font-weight: 600;
    }

    .form-group input,
    .form-group textarea {
        width: 100%;
        box-sizing: border-box;
        padding: 13px;
        border: 1px solid #383838;
        border-radius: 8px;
        outline: none;
        background: #0D0D0D;
        color: #F5F5F5;
        font-family: inherit;
        font-size: 13px;
        resize: vertical;
    }

    .form-group input:focus,
    .form-group textarea:focus {
        border-color: #D71920;
        box-shadow: 0 0 0 3px rgba(215, 25, 32, 0.12);
    }

    .form-group input::placeholder,
    .form-group textarea::placeholder {
        color: #666;
    }

    .create-button {
        width: 100%;
        padding: 13px;
        border: none;
        border-radius: 8px;
        background: #D71920;
        color: white;
        font-weight: 700;
        cursor: pointer;
    }

    .create-button:hover:not(:disabled) {
        background: #B9141B;
    }

    .create-button:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .error {
        padding: 11px;
        border-radius: 7px;
        background: rgba(215, 25, 32, 0.1);
        color: #FF777D;
        font-size: 12px;
    }

    .records-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 22px;
    }

    .records-heading h2 {
        margin-bottom: 8px;
    }

    .refresh-button {
        padding: 9px 12px;
        border: 1px solid #393939;
        border-radius: 7px;
        background: #1C1C1C;
        color: #DDD;
        font-size: 12px;
        cursor: pointer;
    }

    .refresh-button:hover {
        border-color: #D71920;
        color: #F0444B;
    }

    .empty-state {
        padding: 55px 15px;
        text-align: center;
    }

    .empty-icon {
        margin-bottom: 15px;
        color: #D71920;
        font-size: 35px;
    }

    .empty-state h3 {
        margin: 0 0 9px;
        font-size: 15px;
    }

    .empty-state p {
        color: #888;
        font-size: 12px;
    }

    .record-list {
        display: flex;
        flex-direction: column;
        gap: 12px;
    }

    .record-card {
        display: flex;
        gap: 13px;
        padding: 16px;
        border: 1px solid #303030;
        border-radius: 9px;
        background: #191919;
    }

    .record-icon {
        width: 34px;
        height: 34px;
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
        background: rgba(215, 25, 32, 0.13);
        color: #F0444B;
    }

    .record-details {
        min-width: 0;
    }

    .record-details h3 {
        margin: 2px 0 8px;
        font-size: 14px;
    }

    .record-details p {
        margin: 0;
        color: #999;
        font-size: 12px;
        line-height: 1.6;
        overflow-wrap: anywhere;
        white-space: pre-wrap;
    }

    @media (max-width: 1050px) {
        .main-content {
            padding: 30px 25px;
        }

        .content-grid {
            grid-template-columns: 1fr;
        }
    }

    @media (max-width: 650px) {
        .records-layout {
            flex-direction: column;
        }

        .sidebar {
            width: 100%;
            min-height: auto;
            padding: 17px;
        }

        .brand {
            margin-bottom: 20px;
        }

        .nav-section {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
        }

        .nav-label {
            width: 100%;
        }

        .nav-item {
            width: auto;
            margin: 0;
        }

        .sidebar-bottom {
            margin-top: 15px;
        }

        .main-content {
            padding: 25px 17px;
        }

        .welcome-section {
            align-items: flex-start;
        }

        .topbar h1 {
            font-size: 23px;
        }

        .panel {
            padding: 19px;
        }
    }
</style>
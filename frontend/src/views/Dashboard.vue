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
    <div class="dashboard">
        <aside class="sidebar">
            <div class="logo">
                <h2>Messenger</h2>
            </div>

            <nav>
                <p class="nav-heading">MENU</p>

                <router-link to="/dashboard" class="nav-item">
                    <span>🏠</span>
                    Dashboard
                </router-link>

                <router-link to="/chat" class="nav-item">
                    <span>💬</span>
                    Chats
                </router-link>

                <div class="nav-item disabled">
                    <span>👥</span>
                    Contacts
                    <small>Coming soon</small>
                </div>

                <router-link to="/records" class="nav-item">
                    <span>📁</span>
                    Records
                </router-link>

                <p class="nav-heading">ACCOUNT</p>

                <router-link to="/change-password" class="nav-item">
                    <span>⚙️</span>
                    Settings
                </router-link>
            </nav>

            <div class="profile">
                <div class="avatar">
                    {{ auth.currentUser.value?.username?.charAt(0).toUpperCase() || 'U' }}
                </div>

                <div class="user-info">
                    <strong>{{ auth.currentUser.value?.username || 'User' }}</strong>
                    <small>{{ auth.currentUser.value?.email }}</small>
                </div>

                <button class="logout" @click="handleLogout">↪</button>
            </div>
        </aside>

        <main class="main-content">
            <header class="topbar">
                <div>
                    <h1>Dashboard</h1>
                    <p>Welcome back, {{ auth.currentUser.value?.username }}!</p>
                </div>

                <div class="status">
                    <span></span>
                    Online
                </div>
            </header>

            <section class="welcome-card">
                <div>
                    <p class="eyebrow">YOUR MESSENGER</p>
                    <h2>Stay connected.</h2>
                    <p>Your personal space for secure communication and managing your conversations.</p>
                </div>

                <div class="welcome-icon">💬</div>
            </section>

            <section class="section">
                <h2>Quick Access</h2>

                <div class="quick-access">
                    <router-link to="/records" class="quick-card">
                        <span>📁</span>
                        <h3>My Records</h3>
                        <p>Manage your saved records.</p>
                    </router-link>

                    <router-link to="/change-password" class="quick-card">
                        <span>🔐</span>
                        <h3>Security</h3>
                        <p>Change your account password.</p>
                    </router-link>
                </div>
            </section>

            <section class="section">
                <h2>Recent Activity</h2>

                <div class="empty-state">
                    <span>💬</span>
                    <h3>Your conversations will appear here</h3>
                    <p>Messaging will be connected after backend integration.</p>
                </div>
            </section>
        </main>
    </div>
</template>
<style scoped>
    .dashboard {
        min-height: 100vh;
        display: flex;
        background: #080808;
        color: #f5f5f5;
        font-family: Inter, Arial, sans-serif;
    }

    /* Sidebar */

    .sidebar {
        width: 255px;
        background: #101010;
        border-right: 1px solid #292020;
        display: flex;
        flex-direction: column;
        padding: 28px 18px;
        flex-shrink: 0;
    }

    .logo {
        padding: 5px 12px 40px;
    }

    .logo h2 {
        margin: 0;
        font-size: 25px;
        font-weight: 800;
        letter-spacing: -1px;
    }

    .logo h2::first-letter {
        color: #e31b23;
    }

    .nav-heading {
        color: #777;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 2px;
        margin: 22px 12px 12px;
    }

    .nav-item {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 14px 13px;
        margin-bottom: 6px;
        border-radius: 9px;
        color: #aaa;
        text-decoration: none;
        font-size: 14px;
        transition: 0.2s;
    }

    .nav-item span {
        font-size: 19px;
    }

    .nav-item:hover {
        background: #211414;
        color: white;
    }

    .nav-item.router-link-active {
        background: #351010;
        color: #ff363d;
        border-left: 3px solid #e31b23;
    }

    .disabled {
        opacity: 0.55;
        cursor: default;
    }

    .disabled small {
        margin-left: auto;
        font-size: 9px;
        color: #888;
    }

    /* Profile */

    .profile {
        margin-top: auto;
        border-top: 1px solid #292020;
        padding: 20px 5px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #f02a32, #810b12);
        display: grid;
        place-items: center;
        font-weight: bold;
        color: white;
    }

    .user-info {
        display: flex;
        flex-direction: column;
        gap: 5px;
        min-width: 0;
        flex: 1;
    }

    .user-info strong {
        font-size: 13px;
    }

    .user-info small {
        color: #888;
        font-size: 10px;
        overflow-wrap: anywhere;
    }

    .logout {
        background: transparent;
        border: none;
        color: #aaa;
        font-size: 23px;
        cursor: pointer;
    }

    .logout:hover {
        color: #ff363d;
    }

    /* Main content */

    .main-content {
        flex: 1;
        padding: 38px;
        min-width: 0;
        max-width: 1500px;
        margin: 0 auto;
    }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 35px;
    }

    .topbar h1 {
        margin: 0 0 9px;
        font-size: 28px;
        letter-spacing: -0.8px;
    }

    .topbar p {
        color: #888;
        margin: 0;
        font-size: 14px;
    }

    .status {
        display: flex;
        align-items: center;
        gap: 9px;
        font-size: 12px;
        color: #ccc;
        background: #171717;
        padding: 10px 16px;
        border-radius: 30px;
        border: 1px solid #303030;
    }

    .status span {
        width: 8px;
        height: 8px;
        background: #22c55e;
        border-radius: 50%;
    }

    /* Welcome banner */

    .welcome-card {
        background:
            radial-gradient(ellipse at 90% 20%, #571116 0%, transparent 45%),
            linear-gradient(120deg, #171010, #100b0b);
        border: 1px solid #4a171a;
        color: white;
        border-radius: 17px;
        padding: 42px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        box-shadow: 0 12px 40px #0008;
    }

    .eyebrow {
        color: #ff454b;
        font-size: 11px;
        font-weight: bold;
        letter-spacing: 3px;
    }

    .welcome-card h2 {
        font-size: 37px;
        letter-spacing: -1.5px;
        margin: 15px 0;
    }

    .welcome-card p {
        color: #aaa;
        line-height: 1.7;
        max-width: 460px;
        font-size: 14px;
    }

    .welcome-icon {
        font-size: 85px;
        filter: drop-shadow(0 0 20px #e31b2355);
    }

    /* Sections */

    .section {
        margin-top: 38px;
    }

    .section h2 {
        font-size: 19px;
        margin-bottom: 19px;
        letter-spacing: -0.3px;
    }

    /* Quick access */

    .quick-access {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 18px;
    }

    .quick-card {
        background: #141414;
        padding: 25px;
        border-radius: 13px;
        text-decoration: none;
        color: white;
        border: 1px solid #292929;
        transition: 0.2s;
    }

    .quick-card:hover {
        transform: translateY(-3px);
        border-color: #b91c24;
        background: #1b1112;
    }

    .quick-card span {
        font-size: 29px;
    }

    .quick-card h3 {
        margin: 15px 0 8px;
        font-size: 16px;
    }

    .quick-card p {
        color: #888;
        font-size: 13px;
        line-height: 1.6;
    }

    /* Recent activity */

    .empty-state {
        background: #121212;
        border: 1px solid #292929;
        border-radius: 13px;
        padding: 42px 25px;
        text-align: center;
    }

    .empty-state span {
        font-size: 38px;
    }

    .empty-state h3 {
        font-size: 16px;
        margin: 15px 0 9px;
    }

    .empty-state p {
        color: #888;
        font-size: 13px;
        line-height: 1.6;
    }

    /* Responsive */

    @media (max-width: 700px) {
        .sidebar {
            width: 190px;
            padding: 20px 10px;
        }

        .main-content {
            padding: 22px 15px;
        }

        .welcome-card {
            padding: 25px;
        }

        .welcome-icon {
            display: none;
        }

        .quick-access {
            grid-template-columns: 1fr;
        }
    }

    @media (max-width: 480px) {
        .sidebar {
            width: 65px;
            padding: 15px 7px;
        }

        .logo h2 {
            font-size: 0;
        }

        .logo h2::first-letter {
            font-size: 23px;
        }

        .nav-heading,
        .nav-item {
            font-size: 0;
        }

        .nav-item {
            justify-content: center;
            padding: 13px 5px;
        }

        .nav-item span {
            font-size: 20px;
        }

        .disabled small,
        .user-info,
        .logout {
            display: none;
        }

        .profile {
            flex-direction: column;
        }

        .main-content {
            padding: 20px 12px;
        }

        .topbar h1 {
            font-size: 21px;
        }

        .welcome-card h2 {
            font-size: 28px;
        }
    }
</style>
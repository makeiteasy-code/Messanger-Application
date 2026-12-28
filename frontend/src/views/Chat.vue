<script setup>
    import { ref, computed, onMounted, onUnmounted } from 'vue'

    const status = ref('Connecting...')
    const activeTab = ref('chats')
    const activeType = ref('')
    const activeName = ref('')

    const recipient = ref('')
    const message = ref('')
    const newContact = ref('')
    const newGroup = ref('')
    const joinGroupName = ref('')

    const contacts = ref([])
    const conversations = ref({})
    const groups = ref([])
    const groupMessages = ref({})

    let socket = null

    const activeMessages = computed(() => {
        if (!activeName.value) return []

        if (activeType.value === 'private') {
            return conversations.value[activeName.value] || []
        }

        if (activeType.value === 'group') {
            return groupMessages.value[activeName.value] || []
        }

        return []
    })

    const chatList = computed(() => {
        const privateChats = Object.keys(conversations.value).map(name => ({
            name,
            type: 'private'
        }))

        const groupChats = groups.value.map(name => ({
            name,
            type: 'group'
        }))

        return [...privateChats, ...groupChats]
    })

    onMounted(() => {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'

        socket = new WebSocket(
            `${protocol}//${window.location.host}/api/v1/ws/chat`
        )

        socket.onopen = () => {
            status.value = 'Connected'
            getContacts()
            socket.send('/groups')
        }

        socket.onmessage = (event) => {
            const data = event.data
            if (data.startsWith('Your Groups: ')) {
                const groupList = data.replace('Your Groups: ', '')

                if (groupList === 'None') {
                    groups.value = []
                } else {
                    groups.value = groupList.split(', ')

                    groups.value.forEach((name) => {
                        if (!groupMessages.value[name]) {
                            groupMessages.value[name] = []
                        }
                    })
                }

                return
            }

            if (data.startsWith('Your Contacts: ')) {
                const list = data.replace('Your Contacts: ', '')
                contacts.value = list ? list.split(', ') : []
                return
            }

            if (data.includes('Contact List Is Empty')) {
                contacts.value = []
                return
            }

            if (
                data.includes('Joined!') ||
                data.includes('Left The Chat Server!') ||
                data.includes('Connected To Chat') ||
                data.includes('Added To Your Contacts!') ||
                data.includes('Removed From Your Contacts!')
            ) {
                return
            }

            const dmMatch = data.match(/^\[DM\] (.*?): (.*)$/)

            if (dmMatch) {
                const sender = dmMatch[1]

                if (!conversations.value[sender]) {
                    conversations.value[sender] = []
                }

                conversations.value[sender].push({
                    text: dmMatch[2],
                    type: 'received'
                })

                return
            }

            const groupMatch = data.match(/^\[(.*?)\] (.*?): (.*)$/)

            if (groupMatch) {
                const group = groupMatch[1]
                const sender = groupMatch[2]
                const text = groupMatch[3]

                if (!groupMessages.value[group]) {
                    groupMessages.value[group] = []
                }

                if (!groups.value.includes(group)) {
                    groups.value.push(group)
                }

                groupMessages.value[group].push({
                    text: `${sender}: ${text}`,
                    type: 'received'
                })
            }
        }

        socket.onclose = () => {
            status.value = 'Disconnected'
        }

        socket.onerror = () => {
            status.value = 'Connection error'
        }
    })

    onUnmounted(() => {
        if (socket) socket.close()
    })

    function sendCommand(command) {
        if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(command)
        }
    }

    function getContacts() {
        sendCommand('/contacts')
    }

    function addContact() {
        if (!newContact.value.trim()) return

        sendCommand(`/addcontact ${newContact.value.trim()}`)
        newContact.value = ''
    }

    function removeContact(contact) {
        sendCommand(`/removecontact ${contact}`)
        contacts.value = contacts.value.filter(item => item !== contact)
    }

    function selectContact(contact) {
        activeType.value = 'private'
        activeName.value = contact
        recipient.value = contact
        activeTab.value = 'chats'

        if (!conversations.value[contact]) {
            conversations.value[contact] = []
        }
    }

    function createGroup() {
        const name = newGroup.value.trim()
        if (!name) return

        sendCommand(`/create ${name}`)

        if (!groups.value.includes(name)) {
            groups.value.push(name)
        }

        if (!groupMessages.value[name]) {
            groupMessages.value[name] = []
        }

        newGroup.value = ''
        selectGroup(name)
    }

    function joinGroup() {
        const name = joinGroupName.value.trim()
        if (!name) return

        sendCommand(`/join ${name}`)

        if (!groups.value.includes(name)) {
            groups.value.push(name)
        }

        if (!groupMessages.value[name]) {
            groupMessages.value[name] = []
        }

        joinGroupName.value = ''
        selectGroup(name)
    }

    function selectGroup(name) {
        activeType.value = 'group'
        activeName.value = name
        activeTab.value = 'chats'

        if (!groupMessages.value[name]) {
            groupMessages.value[name] = []
        }
    }

    function leaveGroup() {
        if (!activeName.value || activeType.value !== 'group') return

        const name = activeName.value

        sendCommand(`/leave ${name}`)

        groups.value = groups.value.filter(group => group !== name)

        activeName.value = ''
        activeType.value = ''
    }

    function sendMessage() {
        const text = message.value.trim()

        if (!text || !activeName.value) return

        if (!socket || socket.readyState !== WebSocket.OPEN) return

        if (activeType.value === 'private') {
            sendCommand(`/dm ${activeName.value} ${text}`)

            conversations.value[activeName.value].push({
                text,
                type: 'sent'
            })
        }

        if (activeType.value === 'group') {
            sendCommand(`/group ${activeName.value} ${text}`)

            groupMessages.value[activeName.value].push({
                text,
                type: 'sent'
            })
        }

        message.value = ''
    }
</script>

<template>
    <div class="messenger">

        <header class="topbar">
            <h1>Messenger</h1>
            <span :class="['status', status === 'Connected' ? 'online' : '']">
                {{ status }}
            </span>
        </header>

        <main class="layout">

            <aside class="sidebar">

                <nav class="navigation">
                    <button :class="{ selected: activeTab === 'chats' }" @click="activeTab = 'chats'">
                        💬 Chats
                    </button>

                    <button :class="{ selected: activeTab === 'contacts' }" @click="activeTab = 'contacts'">
                        👥 Contacts
                    </button>

                    <button :class="{ selected: activeTab === 'groups' }" @click="activeTab = 'groups'">
                        👨‍👩‍👧 Groups
                    </button>
                </nav>

                <div v-if="activeTab === 'chats'" class="sidebar-content">
                    <h2>Recent Chats</h2>

                    <p v-if="chatList.length === 0" class="empty">
                        No conversations yet.
                    </p>

                    <button v-for="chat in chatList" :key="chat.type + chat.name" class="list-item" :class="{
              selected: activeName === chat.name &&
                        activeType === chat.type
            }" @click="chat.type === 'private'
              ? selectContact(chat.name)
              : selectGroup(chat.name)">
                        {{ chat.type === 'private' ? '👤' : '👥' }}
                        {{ chat.name }}
                    </button>
                </div>

                <div v-if="activeTab === 'contacts'" class="sidebar-content">
                    <h2>Contacts</h2>

                    <form @submit.prevent="addContact" class="add-form">
                        <input v-model="newContact" placeholder="Username">
                        <button type="submit">Add</button>
                    </form>

                    <button class="secondary" @click="getContacts">
                        Refresh Contacts
                    </button>

                    <p v-if="contacts.length === 0" class="empty">
                        No contacts found.
                    </p>

                    <div v-for="contact in contacts" :key="contact" class="contact-item">
                        <button class="contact-name" @click="selectContact(contact)">
                            👤 {{ contact }}
                        </button>

                        <button class="remove" @click="removeContact(contact)">
                            ×
                        </button>
                    </div>
                </div>

                <div v-if="activeTab === 'groups'" class="sidebar-content">
                    <h2>Groups</h2>

                    <form @submit.prevent="createGroup" class="group-form">
                        <input v-model="newGroup" placeholder="New group name">
                        <button type="submit">Create</button>
                    </form>

                    <form @submit.prevent="joinGroup" class="group-form">
                        <input v-model="joinGroupName" placeholder="Existing group name">
                        <button type="submit">Join</button>
                    </form>

                    <h3>Your Groups</h3>

                    <p v-if="groups.length === 0" class="empty">
                        No groups yet.
                    </p>

                    <button v-for="group in groups" :key="group" class="list-item"
                        :class="{ selected: activeName === group && activeType === 'group' }"
                        @click="selectGroup(group)">
                        👥 {{ group }}
                    </button>
                </div>

            </aside>

            <section class="chat-area">

                <template v-if="activeName">

                    <div class="chat-header">
                        <div>
                            <h2>
                                {{ activeType === 'private' ? '👤' : '👥' }}
                                {{ activeName }}
                            </h2>
                            <p>
                                {{ activeType === 'private' ? 'Private conversation' : 'Group conversation' }}
                            </p>
                        </div>

                        <button v-if="activeType === 'group'" class="leave-button" @click="leaveGroup">
                            Leave Group
                        </button>
                    </div>

                    <div class="messages">

                        <p v-if="activeMessages.length === 0" class="empty">
                            No messages yet. Start a conversation!
                        </p>

                        <div v-for="(item, index) in activeMessages" :key="index"
                            :class="['message-bubble', item.type]">
                            {{ item.text }}
                        </div>

                    </div>

                    <form class="message-form" @submit.prevent="sendMessage">
                        <input v-model="message" placeholder="Write a message...">
                        <button type="submit">Send</button>
                    </form>

                </template>

                <div v-else class="welcome">
                    <h2>Welcome to Messenger</h2>
                    <p>Select a chat or contact to start messaging.</p>
                </div>

            </section>

        </main>
    </div>
</template>

<style scoped>
    * {
        box-sizing: border-box;
    }

    .messenger {
        min-height: 100vh;
        background: #080808;
        color: #f5f5f5;
        font-family: Arial, sans-serif;
    }

    .topbar {
        height: 70px;
        padding: 0 30px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #111;
        border-bottom: 1px solid #333;
    }

    .topbar h1 {
        font-size: 23px;
    }

    .status {
        color: #d71920;
        font-size: 13px;
    }

    .status.online {
        color: #4ade80;
    }

    .layout {
        display: flex;
        min-height: calc(100vh - 70px);
    }

    .sidebar {
        width: 340px;
        min-width: 280px;
        background: #151515;
        border-right: 1px solid #333;
        display: flex;
        flex-direction: column;
    }

    .navigation {
        display: flex;
        border-bottom: 1px solid #333;
    }

    .navigation button {
        flex: 1;
        padding: 17px 5px;
        background: transparent;
        color: #aaa;
        border: none;
        cursor: pointer;
        font-size: 13px;
    }

    .navigation button.selected {
        color: white;
        background: #292929;
        border-bottom: 2px solid #d71920;
    }

    .sidebar-content {
        padding: 18px;
    }

    .sidebar-content h2 {
        font-size: 18px;
        margin-bottom: 18px;
    }

    .sidebar-content h3 {
        margin-top: 25px;
        font-size: 14px;
        color: #aaa;
    }

    .list-item {
        display: block;
        width: 100%;
        text-align: left;
        padding: 14px;
        margin: 5px 0;
        border: none;
        border-radius: 7px;
        color: white;
        background: #222;
        cursor: pointer;
    }

    .list-item.selected,
    .list-item:hover {
        background: #3a1719;
    }

    .add-form,
    .group-form {
        display: flex;
        gap: 5px;
        margin-bottom: 12px;
    }

    input {
        min-width: 0;
        flex: 1;
        padding: 12px;
        color: white;
        background: #080808;
        border: 1px solid #444;
        border-radius: 6px;
        outline: none;
    }

    input:focus {
        border-color: #d71920;
    }

    button {
        cursor: pointer;
    }

    .add-form button,
    .group-form button,
    .secondary {
        padding: 10px 12px;
        border: none;
        border-radius: 6px;
        color: white;
        background: #d71920;
    }

    .secondary {
        width: 100%;
        margin-bottom: 15px;
        background: #292929;
    }

    .contact-item {
        display: flex;
        align-items: center;
        margin: 5px 0;
        background: #222;
        border-radius: 6px;
    }

    .contact-name {
        flex: 1;
        padding: 13px;
        text-align: left;
        color: white;
        background: transparent;
        border: none;
    }

    .remove {
        margin: 0 10px;
        color: #ff7777;
        background: transparent;
        border: none;
        font-size: 20px;
    }

    .chat-area {
        flex: 1;
        min-width: 0;
        display: flex;
        flex-direction: column;
        background: #080808;
    }

    .chat-header {
        min-height: 75px;
        padding: 15px 25px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid #333;
    }

    .chat-header h2 {
        font-size: 18px;
    }

    .chat-header p {
        margin-top: 5px;
        color: #888;
        font-size: 12px;
    }

    .leave-button {
        padding: 10px 14px;
        border: none;
        border-radius: 6px;
        background: #292929;
        color: #ff7777;
    }

    .messages {
        flex: 1;
        min-height: 300px;
        max-height: calc(100vh - 190px);
        overflow-y: auto;
        padding: 25px;
        display: flex;
        flex-direction: column;
    }

    .message-bubble {
        max-width: 70%;
        width: fit-content;
        padding: 12px 16px;
        margin: 7px 0;
        border-radius: 12px;
        font-size: 14px;
        overflow-wrap: anywhere;
    }

    .message-bubble.sent {
        align-self: flex-end;
        background: #d71920;
        color: white;
        border-bottom-right-radius: 3px;
    }

    .message-bubble.received {
        align-self: flex-start;
        background: #292929;
        color: white;
        border-bottom-left-radius: 3px;
    }

    .message-form {
        display: flex;
        gap: 10px;
        padding: 18px 25px;
        border-top: 1px solid #333;
    }

    .message-form button {
        padding: 0 25px;
        background: #d71920;
        color: white;
        border: none;
        border-radius: 6px;
    }

    .welcome {
        margin: auto;
        text-align: center;
        padding: 30px;
    }

    .welcome h2 {
        margin-bottom: 10px;
    }

    .welcome p,
    .empty {
        color: #888;
        font-size: 13px;
    }

    .empty {
        padding: 12px 0;
    }

    @media (max-width: 700px) {
        .layout {
            flex-direction: column;
        }

        .sidebar {
            width: 100%;
            min-width: 0;
        }

        .chat-area {
            min-height: 500px;
        }

        .messages {
            max-height: 450px;
        }
    }
</style>
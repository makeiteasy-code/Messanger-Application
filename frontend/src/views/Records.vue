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
  <div>
    <h1>My Records</h1>

    <p v-if="auth.currentUser.value">
      Welcome, {{ auth.currentUser.value.username }}
    </p>

    <h2>Create New Record</h2>

    <form @submit.prevent="createRecord">
      <input v-model="title" type="text" placeholder="Record title" required />

      <br /><br />

      <textarea v-model="content" placeholder="Write your record..." required></textarea>

      <br /><br />

      <button type="submit" :disabled="saving">
        {{ saving ? 'Saving...' : 'Create Record' }}
      </button>
    </form>

    <p v-if="error" style="color: red">{{ error }}</p>

    <hr />

    <h2>Your Records</h2>

    <p v-if="loading">Loading records...</p>

    <p v-else-if="records.length === 0">
      No records found. Create your first record!
    </p>

    <div v-for="record in records" :key="record.id">
      <h3>{{ record.title }}</h3>
      <p>{{ record.content }}</p>
      <hr />
    </div>

    <button @click="router.push('/change-password')">
      Change Password
    </button>

    <button @click="handleLogout">
      Logout
    </button>
  </div>
</template>
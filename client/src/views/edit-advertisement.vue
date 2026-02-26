<template>
  <div class="create-advertisement">
    <h1>{{ isEditMode ? 'Редактировать объявление' : 'Создать объявление' }}</h1>

    <form @submit.prevent="submitForm" class="ad-form">
      <div class="form-group">
        <label for="title">Заголовок:</label>
        <input
          type="text"
          id="title"
          v-model="formData.title"
          required
          placeholder="Название товара"
        >
      </div>

      <div class="form-group">
        <label for="description">Описание:</label>
        <textarea
          id="description"
          v-model="formData.description"
          required
          rows="5"
          placeholder="Подробное описание товара"
        ></textarea>
      </div>

      <div class="form-group">
        <label for="price">Цена (₽):</label>
        <input
          type="number"
          id="price"
          v-model="formData.price"
          required
          min="0"
          step="0.01"
          placeholder="0.00"
        >
      </div>

      <div class="form-group">
        <label for="connection">Номер:</label>
        <input
          type="text"
          id="connection"
          v-model="formData.connection"
          required
          placeholder="+7(911)996-69-99"
        >
      </div>

      <div class="form-group">
        <label for="images">Изображения (максимум 10):</label>
        <input
          type="file"
          id="images"
          multiple
          accept="image/*"
          @change="handleImageUpload"
          ref="fileInput"
        >
        <div v-if="previewImages.length" class="image-previews">
          <div v-for="(image, index) in previewImages" :key="index" class="image-preview">
            <img :src="image.preview" alt="Preview">
            <button type="button" @click="removeImage(index)" class="remove-btn">×</button>
          </div>
        </div>
      </div>

      <button type="submit" :disabled="isLoading">
        {{ isLoading ? (isEditMode ? 'Сохранение...' : 'Создание...') : (isEditMode ? 'Сохранить изменения' : 'Создать объявление') }}
      </button>

      <div v-if="successMessage" class="success-message">
        {{ successMessage }}
      </div>

      <div v-if="error" class="error-message">
        {{ error }}
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

// Определяем режим работы (создание или редактирование)
const isEditMode = computed(() => !!route.params.id)

const formData = ref({
  title: '',
  description: '',
  connection: '',
  price: 0
})

const selectedImages = ref([])
const previewImages = ref([])
const isLoading = ref(false)
const error = ref('')
const ads = ref(null)
const successMessage = ref('')
const fileInput = ref(null)

const handleImageUpload = (event) => {
  const files = event.target.files
  if (selectedImages.value.length + files.length > 10) {
    error.value = 'Можно загрузить не более 10 изображений'
    return
  }

  for (let i = 0; i < files.length; i++) {
    const file = files[i]
    if (!file.type.startsWith('image/')) continue

    selectedImages.value.push(file)

    const reader = new FileReader()
    reader.onload = (e) => {
      previewImages.value.push({
        file: file,
        preview: e.target.result
      })
    }
    reader.readAsDataURL(file)
  }
}

const removeImage = (index) => {
  selectedImages.value.splice(index, 1)
  previewImages.value.splice(index, 1)
}

const fetchAdvertisement = async () => {
  if (!isEditMode.value) return

  isLoading.value = true
  error.value = ''

  try {
    const advertisementId = route.params.id
    console.log('Loading advertisement ID:', advertisementId)

    const headers = {
      'Content-Type': 'application/json'
    }

    if (authStore.token) {
      headers.Authorization = `Bearer ${authStore.token}`
    }

    const url = `http://localhost:8000/viewadvertisements/${advertisementId}`
    const response = await fetch(url, {
      method: 'GET',
      headers: headers
    })

    if (!response.ok) {
      if (response.status === 404) {
        throw new Error('Объявление не найдено')
      }
      throw new Error(`Ошибка при загрузке объявления: ${response.status}`)
    }

    const data = await response.json()
    console.log('Advertisement data:', data)
    ads.value = data

    // Заполняем форму данными объявления
    formData.value = {
      title: data.title || '',
      description: data.description || '',
      connection: data.connection || '',
      price: data.price || 0
    }

    // Если есть существующие изображения, можно добавить их в preview
    if (data.images && data.images.length > 0) {
      // Здесь нужно обработать существующие изображения
      // В зависимости от того, как они приходят с сервера
    }
  } catch (err) {
    error.value = err.message
    console.error('Ошибка загрузки объявления:', err)
  } finally {
    isLoading.value = false
  }
}

const submitForm = async () => {
  isLoading.value = true
  error.value = ''
  successMessage.value = ''

  try {
    const formDataToSend = new FormData()
    formDataToSend.append('title', formData.value.title)
    formDataToSend.append('description', formData.value.description)
    formDataToSend.append('connection', formData.value.connection)
    formDataToSend.append('price', formData.value.price)

    selectedImages.value.forEach((image) => {
      formDataToSend.append('images', image)
    })

    let url = 'http://localhost:8000/advertisements/put'
    let method = 'POST'

    if (isEditMode.value) {
      // Для редактирования используем PUT и добавляем ID
      url = `http://localhost:8000/advertisements/put/${route.params.id}`
      method = 'PUT'
      formDataToSend.append('id', route.params.id)
    }

    const response = await fetch(url, {
      method: method,
      headers: {
        Authorization: `Bearer ${authStore.token}`
      },
      body: formDataToSend
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || `Ошибка при ${isEditMode.value ? 'редактировании' : 'создании'} объявления`)
    }

    const result = await response.json()
    successMessage.value = isEditMode.value
      ? 'Объявление успешно отредактировано'
      : 'Объявление успешно создано'

    if (!isEditMode.value) {
      // Очищаем форму только при создании
      formData.value = { title: '', connection: '', description: '', price: 0 }
      selectedImages.value = []
      previewImages.value = []
      if (fileInput.value) fileInput.value.value = ''
    }

    // Перенаправляем на страницу объявления
    setTimeout(() => {
      router.push(`/viewadvertisement/${result.id}`)
    }, 2000)
  } catch (err) {
    error.value = err.message
    console.error('Ошибка:', err)
  } finally {
    isLoading.value = false
  }
}

// Форматирование цены

onMounted(() => {
  console.log('Route params:', route.params)
  fetchAdvertisement()
})
</script>

<style scoped>
.create-advertisement {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.ad-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  margin-bottom: 8px;
  font-weight: bold;
}

.form-group input,
.form-group textarea {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 16px;
}

.form-group textarea {
  resize: vertical;
}

.image-previews {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 10px;
}

.image-preview {
  position: relative;
  width: 100px;
  height: 100px;
}

.image-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
}

.remove-btn {
  position: absolute;
  top: -5px;
  right: -5px;
  background: red;
  color: white;
  border: none;
  border-radius: 50%;
  width: 20px;
  height: 20px;
  cursor: pointer;
}

button[type="submit"] {
  background-color: #007bff;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
}

button[type="submit"]:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.success-message {
  color: green;
  padding: 10px;
  background-color: #f0fff0;
  border: 1px solid green;
  border-radius: 4px;
}

.error-message {
  color: red;
  padding: 10px;
  background-color: #fff0f0;
  border: 1px solid red;
  border-radius: 4px;
}
</style>

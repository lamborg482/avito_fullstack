<template>
  <div class="create-advertisement">
    <h1>Создать объявление</h1>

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
        <label for="connection">Нормер:</label>
        <input
          type="text"
          id="connection"
          v-model="formData.connection"
          required
          min="0"
          step="0.01"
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
        {{ isLoading ? 'Создание...' : 'Создать объявление' }}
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
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const authStore = useAuthStore()
const router = useRouter()

const formData = ref({ // хранилище
  title: '',
  description: '',
  connection: '',
  price: 0
})

const selectedImages = ref([])// массив выбранных изоброжений
const previewImages = ref([])// масив привью изоброжения
const isLoading = ref(false)// загрузка
const error = ref('')// ошибки
const successMessage = ref('')// сообщение при нормальной работе
const fileInput = ref(null)// ссылка на отправку файлов

const handleImageUpload = (event) => { // функция оброботки изоброжений
  const files = event.target.files
  if (selectedImages.value.length + files.length > 10) { // проверка что бы не загрузили больше 10
    error.value = 'Можно загрузить не более 10 изображений'
    return
  }

  for (let i = 0; i < files.length; i++) { // проверка всех файлов что бы они являлись изоброжением
    const file = files[i]
    if (!file.type.startsWith('image/')) continue

    selectedImages.value.push(file)// если все нормально то добовляеться в переменную file

    // Создаем превью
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

const removeImage = (index) => { // удаление изоброжения
  selectedImages.value.splice(index, 1)// удаляем само изоброжение и его привью
  previewImages.value.splice(index, 1)
}

// отправка формы
const submitForm = async () => {
  isLoading.value = true
  error.value = ''
  successMessage.value = ''

  try {
    const formDataToSend = new FormData() // создаем хранилище
    formDataToSend.append('title', formData.value.title)// титул
    formDataToSend.append('description', formData.value.description)// содержание
    formDataToSend.append('connection', formData.value.connection)
    formDataToSend.append('price', formData.value.price.toString())// цена в строке

    selectedImages.value.forEach((image) => { // добовлем изоброжения
      formDataToSend.append('images', image)
    })

    const response = await fetch('http://localhost:8000/advertisements/create', { // и отпровляем на сервер
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      },
      body: formDataToSend
    })

    if (!response.ok) { // если произошла ошибка во время отправки
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Ошибка при создании объявления')
    }

    const result = await response.json()// если все хорошо
    successMessage.value = 'Объявление успешно создано!'

    // Очищаем форму
    formData.value = { title: '', connection: '', description: '', price: 0 }
    selectedImages.value = []
    previewImages.value = []
    if (fileInput.value) fileInput.value.value = ''

    // Перенаправляем на страницу объявления
    setTimeout(() => {
      router.push(`/advertisement/${result.id}`)
    }, 2000)
  } catch (err) {
    error.value = err.message
    console.error('Ошибка:', err)
  } finally {
    isLoading.value = false
  }
}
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

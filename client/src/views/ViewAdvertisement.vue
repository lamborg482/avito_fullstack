<template>
    <div class="view-advertisement">
        <div v-if="isLoading" class="loading">Загрузка...</div>

        <div v-else-if="error" class="error-message">
            {{ error }}
        </div>

        <div v-else-if="!ads" class="no-ad">
            Объявление не найдено
        </div>

        <div v-else class="ad-content">
            <!-- Галерея изображений с слайдером -->
            <div v-if="ads.images && ads.images.length > 0" class="ad-gallery">
                <!-- Основное изображение с навигацией -->
                <div class="slider-container">
                    <div class="main-image">
                        <img
                            :src="getImageUrl(ads.images[currentImageIndex])"
                            :alt="ads.title"
                            class="slider-image"
                        >
                        <!-- Кнопки навигации -->
                        <button
                            v-if="ads.images.length > 1"
                            @click="prevImage"
                            class="slider-btn slider-btn-prev"
                        >
                            ‹
                        </button>
                        <button
                            v-if="ads.images.length > 1"
                            @click="nextImage"
                            class="slider-btn slider-btn-next"
                        >
                            ›
                        </button>

                        <!-- Счетчик изображений -->
                        <div v-if="ads.images.length > 1" class="image-counter">
                            {{ currentImageIndex + 1 }} / {{ ads.images.length }}
                        </div>
                    </div>
                </div>

                <!-- Миниатюры -->
                <div v-if="ads.images.length > 1" class="thumbnail-list">
                    <div
                        v-for="(image, index) in ads.images"
                        :key="index"
                        class="thumbnail"
                        :class="{ 'thumbnail-active': currentImageIndex === index }"
                        @click="currentImageIndex = index"
                    >
                        <img :src="getImageUrl(image)" :alt="`${ads.title} ${index + 1}`">
                    </div>
                </div>
            </div>

            <div v-else class="ad-image no-image">
                Нет изображения
            </div>

            <div class="ad-details">
                <h1 class="ad-title">{{ ads.title }}</h1>
                <p class="ad-price">{{ formatPrice(ads.price) }} ₽</p>

                <!-- Контактная информация -->
                <div class="ad-contact-section">
                    <h3>Контактная информация</h3>
                    <p v-if="ads.author" class="ad-author">Автор: {{ ads.author.username }}</p>
                    <p v-if="ads.author && ads.author.connection" class="ad-connection">
                        Телефон: {{ ads.author.connection }}
                    </p>
                    <p v-else class="ad-connection-login">
                        <router-link to="/login">Войдите</router-link>, чтобы увидеть контакты
                    </p>
                </div>

                <div class="ad-description-section">
                    <h3>Описание</h3>
                    <p class="ad-description">{{ ads.description }}</p>
                </div>

                <!-- Кнопки управления для владельца -->
                <div v-if="ads.is_owner" class="ad-actions">
                    <button @click="editAdvertisement" class="btn-edit">Редактировать</button>
                    <button @click="deleteAdvertisement" class="btn-delete">Удалить</button>
                </div>

                <p class="ad-date">Опубликовано: {{ formatDate(ads.created_at) }}</p>
            </div>
        </div>
    </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

export default {
  name: 'ViewAdvertisement',

  setup () {
    const route = useRoute()
    const router = useRouter()
    const authStore = useAuthStore()
    const ads = ref(null)
    const isLoading = ref(false)
    const error = ref('')
    const currentImageIndex = ref(0)

    // Загрузка данных объявления
    const fetchAdvertisement = async () => {
      isLoading.value = true
      error.value = ''

      try {
        const advertisementId = route.params.id
        console.log('Loading advertisement ID:', advertisementId)

        if (!advertisementId) {
          throw new Error('ID объявления не указан')
        }

        const authStore = useAuthStore()
        let url
        const headers = {
          'Content-Type': 'application/json'
        }

        if (authStore.isAuthenticated && authStore.token) {
          // Для авторизованных пользователей
          url = `http://localhost:8000/viewadvertisements/${advertisementId}`
          headers.Authorization = `Bearer ${authStore.token}`
        } else {
          // Для неавторизованных пользователей
          url = `http://localhost:8000/public/advertisements/${advertisementId}`
        }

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
      } catch (err) {
        error.value = err.message
        console.error('Ошибка загрузки объявления:', err)
      } finally {
        isLoading.value = false
      }
    }

    // Следующее изображение
    const nextImage = () => {
      if (ads.value.images.length > 0) {
        currentImageIndex.value = (currentImageIndex.value + 1) % ads.value.images.length
      }
    }

    // Предыдущее изображение
    const prevImage = () => {
      if (ads.value.images.length > 0) {
        currentImageIndex.value = (currentImageIndex.value - 1 + ads.value.images.length) % ads.value.images.length
      }
    }

    // Редактирование объявления
    const editAdvertisement = () => {
      router.push(`/edit-advertisement/${ads.value.id}`)
    }

    // Удаление объявления
    const deleteAdvertisement = async () => {
      if (!confirm('Вы уверены, что хотите удалить это объявление?')) {
        return
      }

      try {
        const response = await fetch(`http://localhost:8000/advertisements/${ads.value.id}`, {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${authStore.token}`
          }
        })

        if (!response.ok) {
          throw new Error('Ошибка при удалении объявления')
        }

        alert('Объявление успешно удалено')
        router.push('/')
      } catch (err) {
        error.value = 'Не удалось удалить объявление'
        console.error('Ошибка удаления:', err)
      }
    }

    // Форматирование цены
    const formatPrice = (price) => {
      return new Intl.NumberFormat('ru-RU').format(price)
    }

    // Форматирование даты
    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    // Получение URL изображения
    const getImageUrl = (filename) => {
      return `http://localhost:8000/images/${filename}`
    }

    onMounted(() => {
      console.log('Route params:', route.params)
      fetchAdvertisement()
    })

    return {
      ads,
      isLoading,
      error,
      currentImageIndex,
      formatPrice,
      formatDate,
      getImageUrl,
      nextImage,
      prevImage,
      editAdvertisement,
      deleteAdvertisement
    }
  }
}
</script>

<style scoped>
.view-advertisement {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

.loading, .no-ad, .error-message {
    text-align: center;
    padding: 40px;
    font-size: 18px;
}

.error-message {
    color: #d63031;
    background-color: #ffeaa7;
    border: 1px solid #fab1a0;
    border-radius: 8px;
    padding: 20px;
}

.no-ad {
    color: #636e72;
    background-color: #dfe6e9;
    border-radius: 8px;
}

.ad-content {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 40px;
    margin-top: 20px;
}

.ad-gallery {
    grid-column: 1;
}

/* Стили для слайдера */
.slider-container {
    position: relative;
    margin-bottom: 15px;
}

.main-image {
    width: 100%;
    height: 500px;
    overflow: hidden;
    border-radius: 12px;
    position: relative;
    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.slider-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
}

/* Кнопки навигации слайдера */
.slider-btn {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    background: rgba(255, 255, 255, 0.9);
    border: none;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    font-size: 24px;
    font-weight: bold;
    color: #333;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}

.slider-btn:hover {
    background: white;
    transform: translateY(-50%) scale(1.1);
}

.slider-btn-prev {
    left: 15px;
}

.slider-btn-next {
    right: 15px;
}

/* Счетчик изображений */
.image-counter {
    position: absolute;
    bottom: 15px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 500;
}

/* Миниатюры */
.thumbnail-list {
    display: flex;
    gap: 10px;
    overflow-x: auto;
    padding: 10px 0;
    scrollbar-width: thin;
    scrollbar-color: #007bff #f1f1f1;
}

.thumbnail-list::-webkit-scrollbar {
    height: 6px;
}

.thumbnail-list::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 3px;
}

.thumbnail-list::-webkit-scrollbar-thumb {
    background: #007bff;
    border-radius: 3px;
}

.thumbnail {
    width: 80px;
    height: 80px;
    border-radius: 8px;
    overflow: hidden;
    cursor: pointer;
    flex-shrink: 0;
    border: 2px solid transparent;
    transition: all 0.3s ease;
    opacity: 0.7;
}

.thumbnail:hover {
    border-color: #007bff;
    opacity: 1;
    transform: scale(1.05);
}

.thumbnail-active {
    border-color: #007bff;
    opacity: 1;
    transform: scale(1.05);
}

.thumbnail img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.ad-image.no-image {
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #f8f9fa;
    color: #6c757d;
    height: 300px;
    border-radius: 12px;
    font-size: 18px;
    border: 2px dashed #dee2e6;
}

.ad-details {
    grid-column: 2;
    padding: 20px;
}

.ad-title {
    font-size: 28px;
    font-weight: bold;
    margin: 0 0 20px 0;
    color: #2d3436;
    line-height: 1.2;
}

.ad-price {
    font-size: 32px;
    font-weight: bold;
    color: #007bff;
    margin: 0 0 30px 0;
}

/* Контактная информация */
.ad-contact-section {
    margin-bottom: 30px;
    padding: 20px;
    background-color: #f8f9fa;
    border-radius: 8px;
    border-left: 4px solid #007bff;
}

.ad-contact-section h3 {
    margin: 0 0 15px 0;
    color: #2d3436;
    font-size: 18px;
}

.ad-author {
    font-weight: bold;
    margin: 0 0 10px 0;
    color: #2d3436;
}

.ad-connection {
    font-size: 16px;
    color: #007bff;
    margin: 0;
    font-weight: bold;
}

.ad-connection-login {
    color: #636e72;
    font-style: italic;
}

.ad-connection-login a {
    color: #007bff;
    text-decoration: none;
}

.ad-connection-login a:hover {
    text-decoration: underline;
}

/* Описание */
.ad-description-section {
    margin-bottom: 30px;
}

.ad-description-section h3 {
    font-size: 20px;
    margin: 0 0 15px 0;
    color: #2d3436;
}

.ad-description {
    color: #636e72;
    margin: 0;
    line-height: 1.6;
    font-size: 16px;
    white-space: pre-line;
}

/* Кнопки действий */
.ad-actions {
    margin: 30px 0;
    padding: 20px 0;
    border-top: 1px solid #dfe6e9;
    display: flex;
    gap: 15px;
}

.btn-edit, .btn-delete {
    padding: 12px 24px;
    border: none;
    border-radius: 6px;
    font-size: 16px;
    cursor: pointer;
    transition: all 0.3s ease;
    font-weight: 500;
}

.btn-edit {
    background-color: #007bff;
    color: white;
}

.btn-edit:hover {
    background-color: #0056b3;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,123,255,0.3);
}

.btn-delete {
    background-color: #dc3545;
    color: white;
}

.btn-delete:hover {
    background-color: #c82333;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(220,53,69,0.3);
}

.ad-date {
    color: #b2bec3;
    font-size: 14px;
    margin: 0;
    padding-top: 20px;
    border-top: 1px solid #dfe6e9;
}

@media (max-width: 768px) {
    .ad-content {
        grid-template-columns: 1fr;
        gap: 20px;
    }

    .ad-details {
        grid-column: 1;
    }

    .main-image {
        height: 300px;
    }

    .slider-btn {
        width: 40px;
        height: 40px;
        font-size: 18px;
    }

    .ad-actions {
        flex-direction: column;
    }

    .btn-edit, .btn-delete {
        width: 100%;
    }

    .thumbnail {
        width: 60px;
        height: 60px;
    }
}

/* Анимации */
.slider-image {
    animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
    from {
        opacity: 0.7;
    }
    to {
        opacity: 1;
    }
}
</style>

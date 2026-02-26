<template>
  <div class="home-page">
    <h1 class="title_adve">Все объявления</h1>

    <div v-if="isLoading" class="loading">Загрузка...</div>

    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <div v-else-if="ads.length === 0" class="no-ads">
      Объявлений пока нет
    </div>

    <div v-else class="ads-grid">
      <div v-for="ad in ads" :key="ad.id" class="ad-card" @click="goToAd(ad.id)">
        <div class="ad-image" v-if="ad.images && ad.images.length > 0">
          <img :src="getImageUrl(ad.images[0])" :alt="ad.title">
        </div>
        <div v-else class="ad-image no-image">
          Нет изображения
        </div>

        <div class="ad-content">
          <h3 class="ad_text ad-title">{{ ad.title }}</h3>
          <p class="ad_text ad-price">{{ formatPrice(ad.price) }} ₽</p>
          <p class="ad_text ad-description">{{ truncateText(ad.description, 100) }}</p>
          <p class="ad_text ad-connection">+{{  truncateText(ad.connection, 15) }}</p>
          <p class="ad_text ad-date">{{ formatDate(ad.created_at) }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const ads = ref([])
const isLoading = ref(false)
const error = ref('')

// Функция для загрузки объявлений
const fetchAds = async () => {
  isLoading.value = true
  error.value = ''

  try {
    const response = await fetch('http://localhost:8000/advertisements')// возврощение данных

    if (!response.ok) { // если вернуло ошибку
      throw new Error('Ошибка при загрузке объявлений')
    }

    const data = await response.json()// переводим информацию в строку и в переменную
    ads.value = data
  } catch (err) {
    error.value = err.message
    console.error('Ошибка:', err)
  } finally {
    isLoading.value = false
  }
}

// Форматирование цены
const formatPrice = (price) => {
  return new Intl.NumberFormat('ru-RU').format(price)
}

// Форматирование даты
const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('ru-RU')
}

// Обрезание текста
const truncateText = (text, maxLength) => {
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

// Получение URL изображения
const getImageUrl = (filename) => {
  return `http://localhost:8000/images/${filename}`
}

// Переход к объявлению
const goToAd = (adId) => {
  router.push(`/viewadvertisement/${adId}`)
}

// Загружаем объявления при монтировании компонента
onMounted(() => {
  fetchAds()
})
</script>

<style>
@import '/Users/timurmorozov/Ozon/avito_frontend/src/views/style/homom.css';
</style>

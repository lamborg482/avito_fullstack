<template>
    <div class="all-item">
        <div class="info-profile">
            <div class="info-profile__img-item" :style="{ backgroundImage: `url(${avatarUrl})` }">
                <input type="file" ref="fileInput" @change="handleFileChange" accept="image/*" style="display: none;">
                <button @click="triggerFileInput" class="avatar-upload-btn">Изменить аватар</button>
            </div>
            <span class="info-profile__name-item">{{ authStore.currentUser }}</span>
        </div>
        <div class="control_buttons">
            <span class="control-buttons__ads"><router-link class="rout-title" to="/user/profile">Мои обьявления</router-link></span>
            <span class="control-buttons__orders"><router-link class="rout-title" to="/user/profile/orders">Мои заказы</router-link></span>
            <span class="control-buttons__feedback"><router-link class="rout-title" to="/user/profile/feedback">Мои отзывы</router-link></span>
            <span class="control-buttons__create_ads"><router-link class="rout-title" to="/user/create_ads">Создать обьявление</router-link></span>

        </div>
    </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/authStore'
import { ref } from 'vue'
import axios from 'axios'
import defaultAvatar from '@/assets/reviewsphoto.png'

const authStore = useAuthStore()
const fileInput = ref(null)
const avatarUrl = ref(defaultAvatar)

const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileChange = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  if (!file.type.match('image.*')) {
    alert('Пожалуйста, выберите изображение ')
    return
  }

  if (file.size > 2 * 1024 * 1024) {
    alert('Изображение долбно быть меньше 2MB')
    return
  }

  try {
    const formData = new FormData()
    formData.append('avatar', file)

    await axios.post('/user/upload-avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    avatarUrl.value = URL.createObjectURL(file)
  } catch (error) {
    console.error('Ошибка загрузки аватара:', error)
    alert('Не удалось загрузить аватар')
  }
}
</script>
<style>
.info-profile__img-item {
    width: 100px;
    height: 100px;
    background-size: contain;
    background-repeat: no-repeat;
    background-position: center;
}
</style>

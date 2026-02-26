<template>
  <div class="about">
    <div class="author-cart">
      <h1 class="whod_label">Авторизация</h1>
      <div class="log-in">
        <form class="log-form__all-form" @submit.prevent="submitForm">
          <div class="form-group">
            <label for="username">Имя пользователя:</label>
            <input type="text" id="username" v-model="formData.username" required>
          </div>
          <div class="form-group">
            <label for="password">Пароль:</label>
            <input type="password" id="password" v-model="formData.password" required>
          </div>
          <a class="button_wgod" type="submit" :disabled="isLoading">
            {{ isLoading ? 'Отправка...' : 'Войти' }}
          </a>
          <p v-if="error" class="error-message">{{ error }}</p>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/authStore'
import { useRouter } from 'vue-router'

// инициализация для использования функций
const authStore = useAuthStore()
const router = useRouter()

// данные формы
const formData = ref({
  username: '',
  password: ''
})

const isLoading = ref(false)// загрузка
const error = ref(null)// текст ошибки

const submitForm = async () => { // начало отправки формы
  isLoading.value = true// разрешаем загрузку
  error.value = null// очищаем ошибки

  try {
    // Используем метод login из хранилища!
    await authStore.login(formData.value)// передаем методу login пароль и имя пользователя
    router.push('/dashboard')// если все правильно то перенаправляем на страницу /dashboard
  } catch (err) { // если возникают ошибки то сюда
    if (err.response) {
      error.value = err.response.data?.detail || 'Ошибка входа'
    } else {
      error.value = 'Ошибка соединения с сервером'
    }
    console.error('Ошибка:', err)
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
@import '/Users/timurmorozov/Ozon/avito_frontend/src/views/style/loginView.css';
</style>

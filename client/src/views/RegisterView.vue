<template>
  <div class="all-reg_template">
    <div class="title-reg">
      <h2>Зарегистрироваться</h2>
    </div>
    <div class="reg-form__all-item">
      <form class="reg-form__all-form" @submit.prevent="submitForm">
        <div class="reg-form__all-group__all-all">
          <div class="reg-form__one-group reg-form__all-group">
            <div class="form-group">
              <input class="all-input" type="text" id="username" v-model="formData.username" required placeholder="Ваше Имя">
              <span v-if="errors.username" class="error-text">{{ errors.username }}</span>
            </div>

            <div class="form-group">
              <input class="all-input" type="email" id="email" v-model="formData.email" required placeholder="Ваш Email">
              <span v-if="errors.email" class="error-text">{{ errors.email }}</span>
            </div>
          </div>

          <div class="reg-form__two-group reg-form__all-group">
            <div class="form-group">
              <input class="all-input" type="password" id="password" v-model="formData.password" required placeholder="Придумайте Пароль">
              <span v-if="errors.password" class="error-text">{{ errors.password }}</span>
            </div>

            <div class="form-group">
              <input class="all-input" type="tel" id="phone" v-model="formData.phone" placeholder="Ваш Телефон">
              <span v-if="errors.phone" class="error-text">{{ errors.phone }}</span>
            </div>
          </div>
        </div>

        <a class="register_butt" type="submit" :disabled="isLoading">
          {{ isLoading ? 'Отправка...' : 'Вход' }}
        </a>

        <div v-if="successMessage" class="success-message">
          {{ successMessage }}
        </div>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'RegisterView',
  data () {
    return {
      formData: { // форма
        username: '',
        email: '',
        password: '',
        phone: ''
      },
      errors: { // ошибки валидации формы
        username: '',
        email: '',
        password: '',
        phone: ''
      },
      isLoading: false, // флаг загрузки
      error: null, // ошибки
      successMessage: null// сообщения
    }
  },
  methods: {
    validateForm () { // метод валидации
      let isValid = true
      this.errors = { username: '', email: '', password: '', phone: '' }

      // Валидация username
      if (!this.formData.username.trim()) {
        this.errors.username = 'Имя пользователя обязательно'
        isValid = false
      } else if (this.formData.username.length < 3) {
        this.errors.username = 'Имя пользователя должно быть не менее 3 символов'
        isValid = false
      }

      // Валидация email
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      if (!this.formData.email.trim()) {
        this.errors.email = 'Email обязателен'
        isValid = false
      } else if (!emailRegex.test(this.formData.email)) {
        this.errors.email = 'Введите корректный email'
        isValid = false
      }

      // Валидация password
      if (!this.formData.password) {
        this.errors.password = 'Пароль обязателен'
        isValid = false
      } else if (this.formData.password.length < 6) {
        this.errors.password = 'Пароль должен быть не менее 6 символов'
        isValid = false
      }

      return isValid
    },

    async submitForm () {
      if (!this.validateForm()) {
        return// прерывание отправки если форма не валидная
      }

      this.isLoading = true// если все нормально то оправляем
      this.error = null
      this.successMessage = null

      try {
        const { data } = await axios.post(
          'http://localhost:8000/user/reg_in',
          this.formData,
          {
            headers: {
              'Content-Type': 'application/json'
            },
            withCredentials: true
          }
        )

        this.successMessage = 'Регистрация успешна! Теперь вы можете войти.'
        console.log('Успешная регистрация:', data)

        // Очищаем форму после успешной регистрации
        this.formData = {
          username: '',
          email: '',
          password: '',
          phone: ''
        }
      } catch (error) {
        if (error.response) {
          // Обработка ошибок от сервера
          const detail = error.response.data?.detail || ''

          if (error.response.status === 400) {
            if (detail.includes('Email already registered')) {
              this.error = 'Пользователь с таким email уже существует'
              this.errors.email = 'Email уже занят'
            } else if (detail.includes('Username already taken')) {
              this.error = 'Имя пользователя уже занято'
              this.errors.username = 'Имя пользователя уже занято'
            } else {
              this.error = 'Ошибка валидации данных: ' + detail
            }
          } else if (error.response.status === 500) {
            this.error = 'Ошибка сервера. Попробуйте позже.'
          } else {
            this.error = `Ошибка: ${error.response.status} - ${detail}`
          }
        } else if (error.code === 'ERR_NETWORK') {
          this.error = 'Ошибка соединения с сервером. Проверьте, запущен ли сервер.'
        } else {
          this.error = 'Неизвестная ошибка: ' + error.message
        }
        console.error('Ошибка регистрации:', error)
      } finally {
        this.isLoading = false
      }
    }
  }
}
</script>

<style>
@import "/Users/timurmorozov/Ozon/avito_frontend/src/views/style/registerviwe.css";
</style>

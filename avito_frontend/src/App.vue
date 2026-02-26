<template>
  <div class="all-main__app">
    <div class="main-app">
      <div class="main-app__title">
        <div>
          <h1 class="title-href"><router-link class="rout-title" to="/">Avito</router-link></h1>
        </div>
        <form class="search-wrapper" @submit.prevent="handleSearch">
          <div class="search-container">
            <input
              type="text"
              v-model="searchQuery"
              class="search-input"
              placeholder="Search here!"
              name="text"
            >
            <button type="submit" class="search-button" name="submit">
              <a class="fas fa-search" href="/Users/timurmorozov/Ozon/avito_frontend/src/views/style/img/search_11581194.png" title="поиск иконки"></a>
            </button>
          </div>
        </form>
        <nav class="app-nav">
          <template v-if="authStore.isAuthenticated">
            <!-- Показываем для авторизованных пользователей -->
            <router-link class="button-name button-all" to="/user/profile">{{ authStore.currentUser }}</router-link>
            <router-link class="button-useradve button-all" to="/my_ads">Мои обьявления</router-link>
            <a class="button-exit" @click="handleLogout">Выйти</a>
          </template>
          <template v-else>
            <!-- Показываем для гостей -->
            <router-link to="/user/log_in" class="button-goin button-all">Войти</router-link>
            <router-link to="/user/reg_in" class="button-reg button-all">Регистрация</router-link>
          </template>
        </nav>
      </div>
    </div>
    <div class="reg-log__item">
      <router-view/>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/authStore'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const handleLogout = () => {
  authStore.logout()
  router.push('/')
}
</script>

<style>
@import '/Users/timurmorozov/Ozon/avito_frontend/src/views/style/app_gl_style.css';
</style>

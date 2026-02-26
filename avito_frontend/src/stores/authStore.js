import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

// создаем хранилище с инфой о пользователе состоит из реактивных переменных
export const useAuthStore = defineStore('auth', () => {
  const isLoggedIn = ref(false)// пользователь авторизован или нет
  const username = ref('')// имя пользователя
  const token = ref('')// его токен
  const router = useRouter()// экземляр для навигации
  const refreshToken = ref('') // обновленный токен
  const userAds = ref([]) // массив объявлений пользователя
  const isLoadingAds = ref(false) // состояние загрузки объявлений

  // проверка токена
  const isAuthenticated = computed(() => {
    if (!token.value) return false // если токена нет то false
    return isLoggedIn.value && !isTokenExpired(token.value) // если токен есть но он не просрочен то false в обратном случае true
  })

  const currentUser = computed(() => username.value)// возврощаем текущее имя пользователя

  // функция для проверки токена на истечение
  const isTokenExpired = (token) => {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]))// токен делиться на 3 части разделеные токой, нам нужна втарая чать где есть информация о сроке действия токена
      return payload.exp * 1000 < Date.now() // сравнивает вермя токена с временем на данный момент, если оно меньше то сработает catch так как токен не валидный (истекший )
    } catch {
      return true// токен не валидный
    }
  }

  // функция для обновления токена
  const refreshAuthToken = async () => {
    try {
      const response = await axios.post('http://localhost:8000/user/refresh', { // отправляем на сервер старый токен и куки для сессии
        refresh_token: refreshToken.value// старый токен
      }, {
        withCredentials: true// cookie
      })
      // от сервера мы должнйы получить новый токен и cookie
      token.value = response.data.token// новый токен
      setAuthCookie(response.data.token)// устонавливаем cookie
      return true// возврощяем true
    } catch (error) { // если вовремя отправки сервера или в других сиитуация появляютсья ошибки то выходим их акка и возврозаям false что токен не обновлен
      logout()
      return false
    }
  }

  // функция для установки куки
  const setAuthCookie = (token) => {
    document.cookie = `auth_token=${token}; Path=/; secure; SameSite=Strict; HttpOnly`// установка файлов куки пользователю
  }

  // функция для проверки входа
  const login = async (userData) => {
    try {
      const response = await axios.post(
        'http://localhost:8000/user/log_in', // сервер куда отправляем
        userData, // даные
        { withCredentials: true }// опция в HTTP-запросе, которая указывает на необходимость использования идентификационных данных
      )// отправляем данные на сервер

      // если все правильно то
      isLoggedIn.value = true// пользователь становиться авторизированным
      username.value = userData.username// имя
      token.value = response.data.token// токен
      refreshToken.value = response.data.refresh_token// обновленный токен

      // и созроняем в хранилище
      localStorage.setItem('auth', JSON.stringify({
        username: userData.username,
        refresh_token: response.data.refresh_token
      }))
      setAuthCookie(response.data.token)

      // загружаем объявления пользователя после успешного входа
      await fetchUserAds()
    } catch (error) { // если появляеться какаято ошибка то выводит эти сообшения
      console.error('Login error:', error)
      throw error
    }
  }

  // выход из акка
  const logout = async () => {
    try {
      await axios.post('http://localhost:8000/user/logout', {}, { // отправляем запрос на выход
        withCredentials: true
      })
    } finally { // после этого меняем все данные на то что пользователь вышл
      isLoggedIn.value = false// не авторизован
      username.value = ''// нет имени
      token.value = ''// нет токена
      refreshToken.value = ''// нет обновленного токена
      userAds.value = []// очищаем объявления
      localStorage.removeItem('auth')// кдаляем хранилише
      document.cookie = 'auth_token=; Path=/; Expires=Thu, 01 Jan 1970 00:00:01 GMT;'// сохраняем куки
      router.push('/login')// перенаправлем на страницу логина
    }
  }

  // функция для получения объявлений пользователя
  const fetchUserAds = async () => {
    if (!isAuthenticated.value) return// если пользователь не авторизован, выходим

    isLoadingAds.value = true// начинаем загрузку
    try {
      const response = await axios.get('http://localhost:8000/advertisements', {
        headers: {
          Authorization: `Bearer ${token.value}`// передаем токен в заголовке
        }
      })

      // фильтруем объявления, чтобы показать только те, которые принадлежат текущему пользователю
      // (это временное решение, пока не будет реализован отдельный эндпоинт для получения объявлений пользователя)
      userAds.value = response.data.filter(ad => ad.user_id === currentUser.value.id)
    } catch (error) {
      console.error('Error fetching user ads:', error)
      // если токен истек, пытаемся обновить его
      if (error.response?.status === 401) {
        const refreshed = await refreshAuthToken()
        if (refreshed) {
          await fetchUserAds()// повторно пытаемся получить объявления
        }
      }
    } finally {
      isLoadingAds.value = false// заканчиваем загрузку
    }
  }

  // функция для создания нового объявления
  const createAdvertisement = async (formData) => {
    if (!isAuthenticated.value) {
      throw new Error('User not authenticated')// если пользователь не авторизован
    }

    try {
      const response = await axios.post(
        'http://localhost:8000/advertisements/create',
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data', // важно для загрузки файлов
            Authorization: `Bearer ${token.value}`// передаем токен
          }
        }
      )

      // добавляем новое объявление в список
      userAds.value.unshift(response.data)
      return response.data// возвращаем созданное объявление
    } catch (error) {
      console.error('Error creating advertisement:', error)
      // если токен истек, пытаемся обновить его
      if (error.response?.status === 401) {
        const refreshed = await refreshAuthToken()
        if (refreshed) {
          return await createAdvertisement(formData)// повторно пытаемся создать объявление
        }
      }
      throw error// пробрасываем ошибку дальше
    }
  }

  // функция для удаления объявления
  const deleteAdvertisement = async (adId) => {
    try {
      await axios.delete(`http://localhost:8000/advertisements/${adId}`, {
        headers: {
          Authorization: `Bearer ${token.value}`// передаем токен
        }
      })

      // удаляем объявление из списка
      userAds.value = userAds.value.filter(ad => ad.id !== adId)
    } catch (error) {
      console.error('Error deleting advertisement:', error)
      // если токен истек, пытаемся обновить его
      if (error.response?.status === 401) {
        const refreshed = await refreshAuthToken()
        if (refreshed) {
          await deleteAdvertisement(adId)// повторно пытаемся удалить объявление
        }
      }
      throw error// пробрасываем ошибку дальше
    }
  }

  // инициализация хранилища
  const initialize = async () => {
    const savedAuth = localStorage.getItem('auth')// сохранения локального хранилища
    if (savedAuth) { // если хранилище есть то
      const authData = JSON.parse(savedAuth)// преобразовываем строку JSON в обьект JS
      username.value = authData.username// присваеваем имя
      refreshToken.value = authData.refresh_token// обновленный токен

      try {
        const refreshed = await refreshAuthToken()// проверка токена
        isLoggedIn.value = refreshed// возврощаем true

        // загружаем объявления пользователя после инициализации
        if (refreshed) {
          await fetchUserAds()
        }
      } catch {
        isLoggedIn.value = false// если токен не валидный
      }
    }
  }

  // проверка аунтификации
  const checkAuth = async () => { // функция для проверки
    if (isTokenExpired(token.value) && refreshToken.value) { // проверяем токен на валидность истек или нет
      return await refreshAuthToken()// если все хорошо то обновляем токен
    }
    return isAuthenticated.value // тут проверяем есть ли токен вообще
  }

  initialize()// инииализируем хранилище

  return {
    isLoggedIn,
    username,
    token,
    refreshToken,
    userAds,
    isLoadingAds,
    isAuthenticated,
    currentUser,
    login,
    logout,
    initialize,
    checkAuth,
    refreshAuthToken,
    fetchUserAds,
    createAdvertisement,
    deleteAdvertisement
  }
})

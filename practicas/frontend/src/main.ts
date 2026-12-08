import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { registerUnauthorizedHandler } from './services/http'
import './styles/main.css'

const app = createApp(App)

app.use(createPinia())
app.use(router)

registerUnauthorizedHandler(() => {
  const currentPath = router.currentRoute.value.fullPath
  const isAdminRoute = currentPath.startsWith('/admin')
  router.push({
    name: isAdminRoute ? 'admin-login' : 'login',
    query: { redirect: currentPath },
  })
})

app.mount('#app')

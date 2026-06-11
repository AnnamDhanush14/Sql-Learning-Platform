import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
// Single CSS entrypoint — contains Tailwind directives + platform global styles
import './index.css'
import { setupInterceptors } from './api/interceptors'
import { useAuthStore } from './store/authStore'

// Wire Axios JWT interceptors to our Zustand auth store
setupInterceptors(useAuthStore)

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)

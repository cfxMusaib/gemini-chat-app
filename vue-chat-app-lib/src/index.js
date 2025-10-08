import ChatApp from './ChatApp.vue'

export { ChatApp }

export default {
  install(app) {
    app.component('ChatApp', ChatApp)
  }
}

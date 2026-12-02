// Entry: public booking site
import 'core-js/stable'; // added 2020 for the IE11 travel-agent portal
import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import { installApi } from '../shared/api';
import './styles/main.css';

const app = createApp(App);

installApi(app, { baseURL: process.env.API_URL });
app.use(router);
app.mount('#app');

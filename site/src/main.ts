import { mount } from 'svelte';
import App from './App.svelte';
import '@fontsource-variable/inter/wght.css'; // bundled (OFL-1.1) so text looks the same everywhere and screenshots don't depend on system fonts
import './app.css';
mount(App, { target: document.getElementById('app')! });

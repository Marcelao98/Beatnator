import '@fontsource-variable/outfit';
import '@fontsource/cinzel/600.css';
import '@fontsource/cinzel/800.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';
import './estilo.css';

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>);

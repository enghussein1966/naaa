import { createClient } from '@supabase/supabase-js';

export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  import.meta.env.VITE_SUPABASE_ANON_KEY
);

export const API_URL = import.meta.env.VITE_API_URL;
export const APP_ENV = import.meta.env.VITE_APP_ENV;

export const THEME = {
  color: import.meta.env.VITE_THEME_COLOR || '#000000',
  fontFamily: import.meta.env.VITE_THEME_FONT_FAMILY || 'system-ui',
};

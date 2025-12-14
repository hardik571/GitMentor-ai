import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY

if (!supabaseUrl || !supabaseAnonKey) {
    // In a real app we might throw or log, but for now we'll just let it fail gracefully if vars missing
    console.error("Missing Supabase credentials in .env")
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

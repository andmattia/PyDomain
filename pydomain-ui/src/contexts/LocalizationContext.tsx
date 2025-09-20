import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import { localizationService } from '@services/localization.service'

interface LocalizationContextType {
  currentLanguage: string
  availableLanguages: string[]
  changeLanguage: (language: string) => Promise<void>
  t: (key: string, params?: any) => string
}

const LocalizationContext = createContext<LocalizationContextType | undefined>(undefined)

export const useLocalization = () => {
  const context = useContext(LocalizationContext)
  if (!context) {
    throw new Error('useLocalization must be used within a LocalizationProvider')
  }
  return context
}

interface LocalizationProviderProps {
  children: ReactNode
}

export const LocalizationProvider: React.FC<LocalizationProviderProps> = ({ children }) => {
  const [currentLanguage, setCurrentLanguage] = useState('en')
  const [availableLanguages, setAvailableLanguages] = useState<string[]>(['en'])
  const [isInitialized, setIsInitialized] = useState(false)

  useEffect(() => {
    initializeI18n()
  }, [])

  const initializeI18n = async () => {
    try {
      const languages = await localizationService.getAvailableLanguages()
      setAvailableLanguages(languages)

      const resources: any = {}
      for (const lang of languages) {
        const translations = await localizationService.getTranslations(lang)
        resources[lang] = { translation: translations }
      }

      await i18n
        .use(initReactI18next)
        .init({
          resources,
          lng: localStorage.getItem('language') || 'en',
          fallbackLng: 'en',
          interpolation: {
            escapeValue: false,
          },
        })

      setCurrentLanguage(i18n.language)
      setIsInitialized(true)
    } catch (error) {
      console.error('Failed to initialize i18n:', error)

      // Fallback initialization with default English
      await i18n
        .use(initReactI18next)
        .init({
          resources: {
            en: {
              translation: {
                'welcome': 'Welcome',
                'login': 'Login',
                'logout': 'Logout',
                'dashboard': 'Dashboard',
                'settings': 'Settings',
              },
            },
          },
          lng: 'en',
          fallbackLng: 'en',
          interpolation: {
            escapeValue: false,
          },
        })
      setIsInitialized(true)
    }
  }

  const changeLanguage = async (language: string) => {
    await i18n.changeLanguage(language)
    localStorage.setItem('language', language)
    setCurrentLanguage(language)
  }

  const t = (key: string, params?: any): string => {
    return i18n.t(key, params)
  }

  const value: LocalizationContextType = {
    currentLanguage,
    availableLanguages,
    changeLanguage,
    t,
  }

  if (!isInitialized) {
    return <div>Loading...</div>
  }

  return <LocalizationContext.Provider value={value}>{children}</LocalizationContext.Provider>
}
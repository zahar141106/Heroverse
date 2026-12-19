import { useCallback, useEffect, useMemo, useState } from 'react'
import {
    ArrowLeft,
    Save,
    RefreshCw,
    AlertCircle,
    Check,
    UserRound,
    Box,
    Image as ImageIcon,
    Languages
} from 'lucide-react'

const API_URL = '/api'

const translations = {
    ru: {
        eyebrow: 'HERO / VERSE — CMS',
        title: 'Редактирование персонажа',
        subtitle: 'Основная информация и локализация',
        back: 'К персонажам',
        general: 'Основная информация',
        slug: 'Slug',
        template: 'Шаблон страницы',
        generic: 'Универсальный',
        legacy: 'Существующая страница',
        status: 'Статус публикации',
        draft: 'Черновик',
        published: 'Опубликован',
        language: 'Язык контента',
        russian: 'Русский',
        english: 'Английский',
        name: 'Имя персонажа',
        alias: 'Псевдоним',
        tagline: 'Краткий слоган',
        biography: 'Биография',
        namePlaceholder: 'Например, Bruce Wayne',
        aliasPlaceholder: 'Например, Batman',
        taglinePlaceholder: 'Краткое описание персонажа',
        biographyPlaceholder: 'Расскажите о персонаже...',
        assets: 'Медиафайлы',
        model: '3D-модель',
        cover: 'Обложка',
        modelReady: 'Модель указана',
        modelMissing: 'Модель пока не добавлена',
        coverReady: 'Обложка указана',
        coverMissing: 'Обложка пока не добавлена',
        save: 'Сохранить изменения',
        saving: 'Сохранение...',
        cancel: 'Отмена',
        loading: 'Загрузка персонажа...',
        loadError: 'Не удалось загрузить персонажа.',
        saveError: 'Не удалось сохранить изменения.',
        unauthorized: 'Необходимо войти в аккаунт.',
        forbidden: 'Доступ разрешён только администраторам.',
        invalidSlug: 'Введите корректный slug.',
        invalidName: 'Укажите имя хотя бы на одном языке.',
        saved: 'Изменения успешно сохранены.',
        serverError: 'Ошибка соединения с сервером.',
        id: 'ID персонажа',
        notFound: 'Персонаж не найден.'
    },
    en: {
        eyebrow: 'HERO / VERSE — CMS',
        title: 'Edit character',
        subtitle: 'Basic information and localization',
        back: 'Back to characters',
        general: 'General information',
        slug: 'Slug',
        template: 'Page template',
        generic: 'Generic',
        legacy: 'Existing page',
        status: 'Publication status',
        draft: 'Draft',
        published: 'Published',
        language: 'Content language',
        russian: 'Russian',
        english: 'English',
        name: 'Character name',
        alias: 'Alias',
        tagline: 'Tagline',
        biography: 'Biography',
        namePlaceholder: 'For example, Bruce Wayne',
        aliasPlaceholder: 'For example, Batman',
        taglinePlaceholder: 'A short character description',
        biographyPlaceholder: 'Tell the character story...',
        assets: 'Media files',
        model: '3D model',
        cover: 'Cover image',
        modelReady: 'Model path configured',
        modelMissing: 'No model added yet',
        coverReady: 'Cover path configured',
        coverMissing: 'No cover added yet',
        save: 'Save changes',
        saving: 'Saving...',
        cancel: 'Cancel',
        loading: 'Loading character...',
        loadError: 'Failed to load character.',
        saveError: 'Failed to save changes.',
        unauthorized: 'Please sign in to your account.',
        forbidden: 'Administrator access is required.',
        invalidSlug: 'Enter a valid slug.',
        invalidName: 'Enter a name in at least one language.',
        saved: 'Changes saved successfully.',
        serverError: 'Server connection error.',
        id: 'Character ID',
        notFound: 'Character not found.'
    }
}

function getErrorMessage(data, fallback) {
    return data?.error || data?.message || fallback
}

function normalizeTranslations(items = []) {
    const result = {
        ru: {
            name: '',
            alias: '',
            tagline: '',
            biography: ''
        },
        en: {
            name: '',
            alias: '',
            tagline: '',
            biography: ''
        }
    }

    items.forEach(item => {
        if (item.language_code !== 'ru' && item.language_code !== 'en') return

        result[item.language_code] = {
            name: item.name || '',
            alias: item.alias || '',
            tagline: item.tagline || '',
            biography: item.biography || ''
        }
    })

    return result
}

export default function CharacterEditor({ characterId, language = 'ru', onClose }) {
    const t = translations[language] || translations.ru

    const [access, setAccess] = useState('loading')
    const [csrfToken, setCsrfToken] = useState('')
    const [character, setCharacter] = useState(null)
    const [slug, setSlug] = useState('')
    const [pageTemplate, setPageTemplate] = useState('generic')
    const [status, setStatus] = useState('draft')
    const [contentLanguage, setContentLanguage] = useState('ru')
    const [content, setContent] = useState(normalizeTranslations())
    const [loading, setLoading] = useState(true)
    const [saving, setSaving] = useState(false)
    const [message, setMessage] = useState(null)

    const requestHeaders = useMemo(() => ({
        'Content-Type': 'application/json',
        'X-CSRF-Token': csrfToken
    }), [csrfToken])

    const loadCharacter = useCallback(async () => {
        setLoading(true)
        setMessage(null)

        try {
            const csrfResponse = await fetch(`${API_URL}/auth/csrf`, {
                credentials: 'include'
            })

            const csrfData = await csrfResponse.json().catch(() => ({}))

            if (!csrfResponse.ok || !csrfData.csrf_token) {
                throw new Error(t.serverError)
            }

            setCsrfToken(csrfData.csrf_token)

            const userResponse = await fetch(`${API_URL}/auth/me`, {
                credentials: 'include'
            })

            const userData = await userResponse.json().catch(() => ({}))

            if (!userResponse.ok || !userData.authenticated) {
                setAccess('unauthorized')
                return
            }

            if (userData.user?.role !== 'admin') {
                setAccess('forbidden')
                return
            }

            const response = await fetch(
                `${API_URL}/admin/characters/${characterId}`,
                {
                    method: 'GET',
                    credentials: 'include'
                }
            )

            const data = await response.json().catch(() => ({}))

            if (response.status === 401) {
                setAccess('unauthorized')
                return
            }

            if (response.status === 403) {
                setAccess('forbidden')
                return
            }

            if (response.status === 404) {
                throw new Error(t.notFound)
            }

            if (!response.ok) {
                throw new Error(getErrorMessage(data, t.loadError))
            }

            const item = data.character || data

            setCharacter(item)
            setSlug(item.slug || '')
            setPageTemplate(item.page_template || 'generic')
            setStatus(item.status || 'draft')
            setContent(normalizeTranslations(item.translations || []))
            setAccess('admin')
        } catch (error) {
            setMessage({
                type: 'error',
                text: error.message || t.loadError
            })
            setAccess('error')
        } finally {
            setLoading(false)
        }
    }, [characterId, t.loadError, t.notFound, t.serverError])

    useEffect(() => {
        loadCharacter()
    }, [loadCharacter])

    function updateContent(field, value) {
        setContent(previous => ({
            ...previous,
            [contentLanguage]: {
                ...previous[contentLanguage],
                [field]: value
            }
        }))
    }

    async function handleSave(event) {
        event.preventDefault()
        setMessage(null)

        const normalizedSlug = slug.trim()

        if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(normalizedSlug)) {
            setMessage({ type: 'error', text: t.invalidSlug })
            return
        }

        const characterTranslations = ['ru', 'en']
            .filter(code => content[code].name.trim())
            .map(code => ({
                language_code: code,
                name: content[code].name.trim(),
                alias: content[code].alias.trim(),
                tagline: content[code].tagline.trim(),
                biography: content[code].biography.trim()
            }))

        if (characterTranslations.length === 0) {
            setMessage({ type: 'error', text: t.invalidName })
            return
        }

        setSaving(true)

        try {
            const response = await fetch(
                `${API_URL}/admin/characters/${characterId}`,
                {
                    method: 'PATCH',
                    credentials: 'include',
                    headers: requestHeaders,
                    body: JSON.stringify({
                        slug: normalizedSlug,
                        page_template: pageTemplate,
                        status,
                        translations: characterTranslations
                    })
                }
            )

            const data = await response.json().catch(() => ({}))

            if (response.status === 401) {
                setAccess('unauthorized')
                return
            }

            if (response.status === 403) {
                setAccess('forbidden')
                return
            }

            if (!response.ok) {
                throw new Error(getErrorMessage(data, t.saveError))
            }

            const updatedCharacter = data.character || data

            if (updatedCharacter && updatedCharacter.id) {
                setCharacter(updatedCharacter)
                setSlug(updatedCharacter.slug || normalizedSlug)
                setPageTemplate(updatedCharacter.page_template || pageTemplate)
                setStatus(updatedCharacter.status || status)
                setContent(normalizeTranslations(updatedCharacter.translations || []))
            }

            setMessage({ type: 'success', text: t.saved })
        } catch (error) {
            setMessage({
                type: 'error',
                text: error.message || t.serverError
            })
        } finally {
            setSaving(false)
        }
    }

    function handleClose() {
        if (onClose) {
            onClose()
            return
        }

        window.location.href = '/admin/characters'
    }

    if (loading || access === 'loading') {
        return (
            <div className="character-editor-page">
                <div className="character-editor-status">
                    <RefreshCw size={20} className="admin-status-spinner" />
                    <span>{t.loading}</span>
                </div>
            </div>
        )
    }

    if (access !== 'admin') {
        const errorText = access === 'unauthorized'
            ? t.unauthorized
            : access === 'forbidden'
                ? t.forbidden
                : message?.text || t.loadError

        return (
            <div className="character-editor-page">
                <div className="character-editor-status is-error">
                    <AlertCircle size={26} />
                    <p>{errorText}</p>
                    <button type="button" onClick={handleClose}>
                        <ArrowLeft size={16} />
                        {t.back}
                    </button>
                </div>
            </div>
        )
    }

    const activeContent = content[contentLanguage]

    return (
        <div className="character-editor-page">
            <header className="character-editor-header">
                <div className="character-editor-header-inner">
                    <a href="/" className="logo">
                        HERO<span>VERSE</span>
                    </a>

                    <button
                        type="button"
                        className="character-editor-back"
                        onClick={handleClose}
                    >
                        <ArrowLeft size={16} />
                        {t.back}
                    </button>
                </div>
            </header>

            <main className="character-editor-main">
                <div className="character-editor-heading">
                    <div>
                        <span className="character-editor-eyebrow">{t.eyebrow}</span>
                        <h1>{t.title}</h1>
                        <p>{t.subtitle}</p>
                    </div>

                    <span className="character-editor-id">
                        {t.id} / {character?.id}
                    </span>
                </div>

                {message && (
                    <div className={`character-editor-message is-${message.type}`}>
                        {message.type === 'success'
                            ? <Check size={17} />
                            : <AlertCircle size={17} />}
                        <span>{message.text}</span>
                    </div>
                )}

                <form onSubmit={handleSave}>
                    <section className="character-editor-panel">
                        <div className="character-editor-section-heading">
                            <div>
                                <span className="character-editor-section-index">01</span>
                                <h2>{t.general}</h2>
                            </div>
                        </div>

                        <div className="character-editor-fields">
                            <label className="character-editor-field">
                                <span>{t.slug}</span>
                                <input
                                    type="text"
                                    value={slug}
                                    onChange={event => setSlug(
                                        event.target.value
                                            .toLowerCase()
                                            .replace(/[^a-z0-9-]/g, '')
                                    )}
                                    maxLength={100}
                                    pattern="[a-z0-9]+(?:-[a-z0-9]+)*"
                                    required
                                />
                            </label>

                            <label className="character-editor-field">
                                <span>{t.template}</span>
                                <select
                                    value={pageTemplate}
                                    onChange={event => setPageTemplate(event.target.value)}
                                >
                                    <option value="generic">{t.generic}</option>
                                    <option value="legacy">{t.legacy}</option>
                                </select>
                            </label>

                            <label className="character-editor-field">
                                <span>{t.status}</span>
                                <select
                                    value={status}
                                    onChange={event => setStatus(event.target.value)}
                                >
                                    <option value="draft">{t.draft}</option>
                                    <option value="published">{t.published}</option>
                                </select>
                            </label>
                        </div>
                    </section>

                    <section className="character-editor-panel">
                        <div className="character-editor-section-heading">
                            <div>
                                <span className="character-editor-section-index">02</span>
                                <h2>{t.language}</h2>
                            </div>
                            <Languages size={19} />
                        </div>

                        <div className="character-editor-language-tabs">
                            <button
                                type="button"
                                className={contentLanguage === 'ru' ? 'is-active' : ''}
                                onClick={() => setContentLanguage('ru')}
                            >
                                {t.russian}
                                {content.ru.name && <Check size={14} />}
                            </button>

                            <button
                                type="button"
                                className={contentLanguage === 'en' ? 'is-active' : ''}
                                onClick={() => setContentLanguage('en')}
                            >
                                {t.english}
                                {content.en.name && <Check size={14} />}
                            </button>
                        </div>

                        <div className="character-editor-fields">
                            <label className="character-editor-field">
                                <span>{t.name}</span>
                                <input
                                    type="text"
                                    value={activeContent.name}
                                    onChange={event => updateContent('name', event.target.value)}
                                    placeholder={t.namePlaceholder}
                                    maxLength={150}
                                />
                            </label>

                            <label className="character-editor-field">
                                <span>{t.alias}</span>
                                <input
                                    type="text"
                                    value={activeContent.alias}
                                    onChange={event => updateContent('alias', event.target.value)}
                                    placeholder={t.aliasPlaceholder}
                                    maxLength={150}
                                />
                            </label>

                            <label className="character-editor-field is-full">
                                <span>{t.tagline}</span>
                                <input
                                    type="text"
                                    value={activeContent.tagline}
                                    onChange={event => updateContent('tagline', event.target.value)}
                                    placeholder={t.taglinePlaceholder}
                                    maxLength={300}
                                />
                            </label>

                            <label className="character-editor-field is-full">
                                <span>{t.biography}</span>
                                <textarea
                                    value={activeContent.biography}
                                    onChange={event => updateContent('biography', event.target.value)}
                                    placeholder={t.biographyPlaceholder}
                                    rows={7}
                                />
                            </label>
                        </div>
                    </section>

                    <section className="character-editor-panel">
                        <div className="character-editor-section-heading">
                            <div>
                                <span className="character-editor-section-index">03</span>
                                <h2>{t.assets}</h2>
                            </div>
                        </div>

                        <div className="character-editor-assets">
                            <div className="character-editor-asset">
                                <div className="character-editor-asset-icon">
                                    <Box size={21} />
                                </div>
                                <div>
                                    <strong>{t.model}</strong>
                                    <span>
                                        {character?.model_path ? t.modelReady : t.modelMissing}
                                    </span>
                                    {character?.model_path && (
                                        <small>{character.model_path}</small>
                                    )}
                                </div>
                            </div>

                            <div className="character-editor-asset">
                                <div className="character-editor-asset-icon">
                                    <ImageIcon size={21} />
                                </div>
                                <div>
                                    <strong>{t.cover}</strong>
                                    <span>
                                        {character?.image_path ? t.coverReady : t.coverMissing}
                                    </span>
                                    {character?.image_path && (
                                        <small>{character.image_path}</small>
                                    )}
                                </div>
                            </div>
                        </div>
                    </section>

                    <div className="character-editor-actions">
                        <button
                            type="button"
                            className="character-editor-cancel"
                            onClick={handleClose}
                            disabled={saving}
                        >
                            {t.cancel}
                        </button>

                        <button
                            type="submit"
                            className="character-editor-save"
                            disabled={saving}
                        >
                            {saving
                                ? <RefreshCw size={17} className="admin-status-spinner" />
                                : <Save size={17} />}
                            {saving ? t.saving : t.save}
                        </button>
                    </div>
                </form>
            </main>
        </div>
    )
}

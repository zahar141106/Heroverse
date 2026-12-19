import { useCallback, useEffect, useMemo, useState } from 'react'
import {
    ArrowLeft,
    Search,
    Plus,
    RefreshCw,
    UserRound,
    Box,
    Image as ImageIcon,
    Trash2,
    X,
    Check,
    AlertCircle,
    Pencil
} from 'lucide-react'
import CharacterEditor from './CharacterEditor'

const API_URL = '/api'

const translations = {
    ru: {
        title: 'Управление персонажами',
        subtitle: 'Создание и управление персонажами HeroVerse',
        back: 'На главную',
        total: 'Всего персонажей',
        search: 'Поиск по имени или slug...',
        all: 'Все',
        published: 'Опубликованные',
        drafts: 'Черновики',
        create: 'Добавить персонажа',
        createTitle: 'Новый персонаж',
        name: 'Имя персонажа',
        namePlaceholder: 'Например, Bruce Wayne',
        slug: 'Slug',
        slugPlaceholder: 'bruce-wayne',
        slugHint: 'Только латинские буквы в нижнем регистре, цифры и дефисы.',
        createSubmit: 'Создать черновик',
        cancel: 'Отмена',
        creating: 'Создание...',
        refresh: 'Обновить',
        draft: 'Черновик',
        publishedStatus: 'Опубликован',
        modelReady: '3D-модель добавлена',
        modelMissing: '3D-модель не добавлена',
        imageReady: 'Обложка добавлена',
        imageMissing: 'Обложка отсутствует',
        edit: 'Редактировать',
        delete: 'Удалить',
        deleteConfirm: 'Удалить персонажа? Это действие нельзя отменить.',
        empty: 'Персонажи не найдены',
        emptyHint: 'Попробуйте изменить поисковый запрос или создайте нового персонажа.',
        noImage: 'Нет обложки',
        noName: 'Без названия',
        unauthorized: 'Необходимо войти в аккаунт.',
        forbidden: 'Доступ разрешён только администраторам.',
        loadError: 'Не удалось загрузить персонажей.',
        createError: 'Не удалось создать персонажа.',
        deleteError: 'Не удалось удалить персонажа.',
        invalidName: 'Введите имя персонажа.',
        invalidSlug: 'Введите корректный slug.',
        slugExists: 'Персонаж с таким slug уже существует.',
        created: 'Персонаж успешно создан.',
        deleted: 'Персонаж удалён.',
        loading: 'Загрузка...',
        serverError: 'Ошибка соединения с сервером.',
        id: 'ID',
        noCharacters: 'Пока нет персонажей'
    },
    en: {
        title: 'Character Management',
        subtitle: 'Create and manage HeroVerse characters',
        back: 'Back to home',
        total: 'Total characters',
        search: 'Search by name or slug...',
        all: 'All',
        published: 'Published',
        drafts: 'Drafts',
        create: 'Add character',
        createTitle: 'New character',
        name: 'Character name',
        namePlaceholder: 'For example, Bruce Wayne',
        slug: 'Slug',
        slugPlaceholder: 'bruce-wayne',
        slugHint: 'Use lowercase Latin letters, numbers and hyphens only.',
        createSubmit: 'Create draft',
        cancel: 'Cancel',
        creating: 'Creating...',
        refresh: 'Refresh',
        draft: 'Draft',
        publishedStatus: 'Published',
        modelReady: '3D model added',
        modelMissing: 'No 3D model',
        imageReady: 'Cover added',
        imageMissing: 'No cover',
        edit: 'Edit',
        delete: 'Delete',
        deleteConfirm: 'Delete this character? This action cannot be undone.',
        empty: 'No characters found',
        emptyHint: 'Try changing your search or create a new character.',
        noImage: 'No cover',
        noName: 'Untitled',
        unauthorized: 'Please sign in to your account.',
        forbidden: 'Administrator access is required.',
        loadError: 'Failed to load characters.',
        createError: 'Failed to create character.',
        deleteError: 'Failed to delete character.',
        invalidName: 'Enter a character name.',
        invalidSlug: 'Enter a valid slug.',
        slugExists: 'A character with this slug already exists.',
        created: 'Character created successfully.',
        deleted: 'Character deleted.',
        loading: 'Loading...',
        serverError: 'Server connection error.',
        id: 'ID',
        noCharacters: 'No characters yet'
    }
}

function getCharacterName(character, language, fallback) {
    const items = character.translations || []
    const translation =
        items.find(item => item.language_code === language) ||
        items.find(item => item.language_code === 'en') ||
        items[0]

    return translation?.name || fallback
}

function getCharacterAlias(character, language) {
    const items = character.translations || []
    const translation =
        items.find(item => item.language_code === language) ||
        items.find(item => item.language_code === 'en') ||
        items[0]

    return translation?.alias || ''
}

function getErrorMessage(data, fallback) {
    if (!data) return fallback
    return data.error || data.message || fallback
}

export default function AdminCharacters({ language = 'ru' }) {
    const t = translations[language] || translations.ru
    const editId = new URLSearchParams(window.location.search).get('edit')

    const [access, setAccess] = useState('loading')
    const [csrfToken, setCsrfToken] = useState('')
    const [characters, setCharacters] = useState([])
    const [loading, setLoading] = useState(true)
    const [refreshing, setRefreshing] = useState(false)
    const [search, setSearch] = useState('')
    const [filter, setFilter] = useState('all')
    const [showCreateForm, setShowCreateForm] = useState(false)
    const [characterName, setCharacterName] = useState('')
    const [characterSlug, setCharacterSlug] = useState('')
    const [creating, setCreating] = useState(false)
    const [deletingId, setDeletingId] = useState(null)
    const [message, setMessage] = useState(null)

    const requestHeaders = useMemo(() => ({
        'Content-Type': 'application/json',
        'X-CSRF-Token': csrfToken
    }), [csrfToken])

    const loadCharacters = useCallback(async (showRefresh = false) => {
        if (showRefresh) {
            setRefreshing(true)
        } else {
            setLoading(true)
        }

        try {
            const response = await fetch(`${API_URL}/admin/characters`, {
                method: 'GET',
                credentials: 'include'
            })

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
                throw new Error(getErrorMessage(data, t.loadError))
            }

            setCharacters(Array.isArray(data.characters) ? data.characters : [])
            setAccess('admin')
        } catch (error) {
            setMessage({
                type: 'error',
                text: error.message || t.serverError
            })
        } finally {
            setLoading(false)
            setRefreshing(false)
        }
    }, [t.loadError, t.serverError])

    useEffect(() => {
        let cancelled = false

        async function initialize() {
            try {
                const csrfResponse = await fetch(`${API_URL}/auth/csrf`, {
                    method: 'GET',
                    credentials: 'include'
                })

                const csrfData = await csrfResponse.json().catch(() => ({}))

                if (!csrfResponse.ok || !csrfData.csrf_token) {
                    throw new Error(t.serverError)
                }

                if (cancelled) return

                setCsrfToken(csrfData.csrf_token)

                const userResponse = await fetch(`${API_URL}/auth/me`, {
                    method: 'GET',
                    credentials: 'include'
                })

                const userData = await userResponse.json().catch(() => ({}))

                if (cancelled) return

                if (!userResponse.ok || !userData.authenticated) {
                    setAccess('unauthorized')
                    setLoading(false)
                    return
                }

                if (userData.user?.role !== 'admin') {
                    setAccess('forbidden')
                    setLoading(false)
                    return
                }

                setAccess('admin')

                const charactersResponse = await fetch(`${API_URL}/admin/characters`, {
                    method: 'GET',
                    credentials: 'include'
                })

                const charactersData = await charactersResponse.json().catch(() => ({}))

                if (cancelled) return

                if (charactersResponse.status === 401) {
                    setAccess('unauthorized')
                    return
                }

                if (charactersResponse.status === 403) {
                    setAccess('forbidden')
                    return
                }

                if (!charactersResponse.ok) {
                    throw new Error(getErrorMessage(charactersData, t.loadError))
                }

                setCharacters(
                    Array.isArray(charactersData.characters)
                        ? charactersData.characters
                        : []
                )
            } catch (error) {
                if (!cancelled) {
                    setMessage({
                        type: 'error',
                        text: error.message || t.serverError
                    })
                    setAccess('error')
                }
            } finally {
                if (!cancelled) {
                    setLoading(false)
                }
            }
        }

        initialize()

        return () => {
            cancelled = true
        }
    }, [t.loadError, t.serverError])

    useEffect(() => {
        const handleLanguageChange = event => {
            if (event.detail?.language) {
                window.dispatchEvent(new CustomEvent('heroverse-language-changed', {
                    detail: event.detail
                }))
            }
        }

        window.addEventListener('heroverse-language-toggle', handleLanguageChange)

        return () => {
            window.removeEventListener('heroverse-language-toggle', handleLanguageChange)
        }
    }, [])

    const filteredCharacters = useMemo(() => {
        const normalizedSearch = search.trim().toLowerCase()

        return characters.filter(character => {
            const matchesFilter =
                filter === 'all' ||
                (filter === 'published' && character.status === 'published') ||
                (filter === 'draft' && character.status === 'draft')

            if (!matchesFilter) return false
            if (!normalizedSearch) return true

            const name = getCharacterName(character, language, '').toLowerCase()
            const alias = getCharacterAlias(character, language).toLowerCase()
            const slug = (character.slug || '').toLowerCase()

            return (
                name.includes(normalizedSearch) ||
                alias.includes(normalizedSearch) ||
                slug.includes(normalizedSearch)
            )
        })
    }, [characters, filter, language, search])

    const counts = useMemo(() => ({
        all: characters.length,
        published: characters.filter(item => item.status === 'published').length,
        draft: characters.filter(item => item.status === 'draft').length
    }), [characters])

    async function handleCreate(event) {
        event.preventDefault()
        setMessage(null)

        const name = characterName.trim()
        const slug = characterSlug.trim()

        if (!name) {
            setMessage({ type: 'error', text: t.invalidName })
            return
        }

        if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
            setMessage({ type: 'error', text: t.invalidSlug })
            return
        }

        if (characters.some(character => character.slug === slug)) {
            setMessage({ type: 'error', text: t.slugExists })
            return
        }

        setCreating(true)

        try {
            const response = await fetch(`${API_URL}/admin/characters`, {
                method: 'POST',
                credentials: 'include',
                headers: requestHeaders,
                body: JSON.stringify({
                    slug,
                    page_template: 'generic',
                    status: 'draft',
                    theme_config: {},
                    translations: [{
                        language_code: language === 'en' ? 'en' : 'ru',
                        name
                    }]
                })
            })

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
                throw new Error(getErrorMessage(data, t.createError))
            }

            setCharacters(previous => [
                data.character || data,
                ...previous
            ])

            setCharacterName('')
            setCharacterSlug('')
            setShowCreateForm(false)
            setMessage({ type: 'success', text: t.created })
        } catch (error) {
            setMessage({
                type: 'error',
                text: error.message || t.serverError
            })
        } finally {
            setCreating(false)
        }
    }

    async function handleDelete(character) {
        if (!window.confirm(t.deleteConfirm)) return

        setDeletingId(character.id)
        setMessage(null)

        try {
            const response = await fetch(`${API_URL}/admin/characters/${character.id}`, {
                method: 'DELETE',
                credentials: 'include',
                headers: requestHeaders
            })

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
                throw new Error(getErrorMessage(data, t.deleteError))
            }

            setCharacters(previous =>
                previous.filter(item => item.id !== character.id)
            )

            setMessage({ type: 'success', text: t.deleted })
        } catch (error) {
            setMessage({
                type: 'error',
                text: error.message || t.serverError
            })
        } finally {
            setDeletingId(null)
        }
    }

    function handleEdit(character) {
        window.location.href = `/admin/characters?edit=${character.id}`
    }

    function handleBack() {
        window.location.href = '/'
    }

    if (editId && access !== 'unauthorized' && access !== 'forbidden' && access !== 'error') {
        return (
            <CharacterEditor
                characterId={editId}
                language={language}
                onClose={() => {
                    window.location.href = '/admin/characters'
                }}
            />
        )
    }

    if (access === 'loading' || (loading && access === 'admin')) {
        return (
            <div className="admin-characters-page">
                <div className="admin-page-status">
                    <RefreshCw size={20} className="admin-status-spinner" />
                    <span>{t.loading}</span>
                </div>
            </div>
        )
    }

    if (access === 'unauthorized' || access === 'forbidden' || access === 'error') {
        const statusText = access === 'unauthorized'
            ? t.unauthorized
            : access === 'forbidden'
                ? t.forbidden
                : message?.text || t.serverError

        return (
            <div className="admin-characters-page">
                <div className="admin-access-message">
                    <AlertCircle size={30} />
                    <p>{statusText}</p>
                    <button type="button" onClick={handleBack}>
                        <ArrowLeft size={16} />
                        {t.back}
                    </button>
                </div>
            </div>
        )
    }

    return (
        <div className="admin-characters-page">
            <header className="header">
                <div className="header-inner">
                    <a href="/" className="logo">
                        HERO<span>VERSE</span>
                    </a>

                    <div className="header-actions">
                        <button
                            type="button"
                            className="admin-back-link"
                            onClick={handleBack}
                        >
                            <ArrowLeft size={16} />
                            {t.back}
                        </button>
                    </div>
                </div>
            </header>

            <main className="admin-characters-main">
                <div className="admin-characters-heading">
                    <div>
                        <span className="admin-characters-eyebrow">
                            HERO / VERSE — CMS
                        </span>
                        <h1>{t.title}</h1>
                        <p>{t.subtitle}</p>
                    </div>

                    <div className="admin-characters-total">
                        <span>{t.total}</span>
                        <strong>{counts.all}</strong>
                    </div>
                </div>

                {message && (
                    <div className={`admin-message admin-message-${message.type}`}>
                        {message.type === 'success'
                            ? <Check size={17} />
                            : <AlertCircle size={17} />}
                        <span>{message.text}</span>
                        <button
                            type="button"
                            onClick={() => setMessage(null)}
                            aria-label="Close"
                        >
                            <X size={16} />
                        </button>
                    </div>
                )}

                <section className="admin-characters-panel">
                    <div className="admin-characters-toolbar">
                        <div className="admin-characters-controls">
                            <label className="admin-characters-search">
                                <Search size={18} />
                                <input
                                    type="search"
                                    value={search}
                                    onChange={event => setSearch(event.target.value)}
                                    placeholder={t.search}
                                />
                            </label>

                            <div className="admin-characters-filters">
                                <button
                                    type="button"
                                    className={filter === 'all' ? 'active' : ''}
                                    onClick={() => setFilter('all')}
                                >
                                    {t.all}
                                    <span>{counts.all}</span>
                                </button>

                                <button
                                    type="button"
                                    className={filter === 'published' ? 'active' : ''}
                                    onClick={() => setFilter('published')}
                                >
                                    {t.published}
                                    <span>{counts.published}</span>
                                </button>

                                <button
                                    type="button"
                                    className={filter === 'draft' ? 'active' : ''}
                                    onClick={() => setFilter('draft')}
                                >
                                    {t.drafts}
                                    <span>{counts.draft}</span>
                                </button>
                            </div>
                        </div>

                        <div className="admin-characters-toolbar-actions">
                            <button
                                type="button"
                                className="admin-character-action-button"
                                onClick={() => loadCharacters(true)}
                                disabled={refreshing}
                                title={t.refresh}
                            >
                                <RefreshCw
                                    size={17}
                                    className={refreshing ? 'admin-status-spinner' : ''}
                                />
                            </button>

                            <button
                                type="button"
                                className="admin-characters-create-button"
                                onClick={() => {
                                    setShowCreateForm(previous => !previous)
                                    setMessage(null)
                                }}
                            >
                                {showCreateForm ? <X size={17} /> : <Plus size={17} />}
                                {t.create}
                            </button>
                        </div>
                    </div>

                    {showCreateForm && (
                        <form
                            className="admin-characters-create-panel"
                            onSubmit={handleCreate}
                        >
                            <div className="admin-characters-create-heading">
                                <div>
                                    <span className="admin-characters-eyebrow">
                                        NEW ENTRY
                                    </span>
                                    <h2>{t.createTitle}</h2>
                                </div>
                            </div>

                            <div className="admin-characters-form-grid">
                                <label className="admin-characters-form-field">
                                    <span>{t.name}</span>
                                    <input
                                        type="text"
                                        value={characterName}
                                        onChange={event => setCharacterName(event.target.value)}
                                        placeholder={t.namePlaceholder}
                                        maxLength={150}
                                        required
                                    />
                                </label>

                                <label className="admin-characters-form-field">
                                    <span>{t.slug}</span>
                                    <input
                                        type="text"
                                        value={characterSlug}
                                        onChange={event => setCharacterSlug(
                                            event.target.value
                                                .toLowerCase()
                                                .replace(/[^a-z0-9-]/g, '')
                                        )}
                                        placeholder={t.slugPlaceholder}
                                        maxLength={100}
                                        pattern="[a-z0-9]+(?:-[a-z0-9]+)*"
                                        required
                                    />
                                    <small className="admin-characters-form-hint">
                                        {t.slugHint}
                                    </small>
                                </label>
                            </div>

                            <div className="admin-characters-form-actions">
                                <button
                                    type="button"
                                    className="admin-character-action-button"
                                    onClick={() => setShowCreateForm(false)}
                                    disabled={creating}
                                >
                                    {t.cancel}
                                </button>

                                <button
                                    type="submit"
                                    className="admin-characters-create-button"
                                    disabled={creating}
                                >
                                    <Plus size={17} />
                                    {creating ? t.creating : t.createSubmit}
                                </button>
                            </div>
                        </form>
                    )}

                    <div className="admin-characters-grid">
                        {filteredCharacters.map(character => {
                            const name = getCharacterName(
                                character,
                                language,
                                t.noName
                            )

                            const alias = getCharacterAlias(character, language)

                            return (
                                <article
                                    className="admin-character-card"
                                    key={character.id}
                                >
                                    <div className="admin-character-image">
                                        {character.image_path ? (
                                            <img
                                                src={character.image_path}
                                                alt={name}
                                                loading="lazy"
                                            />
                                        ) : (
                                            <div className="admin-character-image-placeholder">
                                                <UserRound size={38} />
                                                <span>{t.noImage}</span>
                                            </div>
                                        )}

                                        <span className={`admin-character-status ${character.status === 'published' ? 'is-published' : 'is-draft'}`}>
                                            {character.status === 'published'
                                                ? t.publishedStatus
                                                : t.draft}
                                        </span>
                                    </div>

                                    <div className="admin-character-content">
                                        <div className="admin-character-identity">
                                            <span className="admin-character-id">
                                                {t.id} / {character.id}
                                            </span>
                                            <h3>{name}</h3>
                                            {alias && <p>{alias}</p>}
                                        </div>

                                        <div className="admin-character-meta">
                                            <span className="admin-character-slug">
                                                {character.slug}
                                            </span>

                                            <div className="admin-character-model-state">
                                                <span>
                                                    <Box size={14} />
                                                    {character.model_path
                                                        ? t.modelReady
                                                        : t.modelMissing}
                                                </span>
                                                <span>
                                                    <ImageIcon size={14} />
                                                    {character.image_path
                                                        ? t.imageReady
                                                        : t.imageMissing}
                                                </span>
                                            </div>
                                        </div>

                                        <div className="admin-character-actions">
                                            <span className="admin-character-readonly">
                                                {character.page_template || 'generic'}
                                            </span>

                                            <button
                                                type="button"
                                                className="admin-character-action-button"
                                                onClick={() => handleEdit(character)}
                                                title={t.edit}
                                                aria-label={t.edit}
                                            >
                                                <Pencil size={16} />
                                            </button>

                                            <button
                                                type="button"
                                                className="admin-character-action-button is-danger"
                                                onClick={() => handleDelete(character)}
                                                disabled={deletingId === character.id}
                                                title={t.delete}
                                                aria-label={t.delete}
                                            >
                                                {deletingId === character.id
                                                    ? <RefreshCw size={16} className="admin-status-spinner" />
                                                    : <Trash2 size={16} />}
                                            </button>
                                        </div>
                                    </div>
                                </article>
                            )
                        })}
                    </div>

                    {filteredCharacters.length === 0 && (
                        <div className="admin-characters-empty">
                            <UserRound size={34} />
                            <h3>{characters.length === 0 ? t.noCharacters : t.empty}</h3>
                            <p>{t.emptyHint}</p>
                        </div>
                    )}

                    <div className="admin-characters-footer">
                        <span>
                            {filteredCharacters.length} / {characters.length}
                        </span>
                        <span>HERO / VERSE CMS</span>
                    </div>
                </section>
            </main>
        </div>
    )
}

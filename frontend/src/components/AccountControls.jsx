
import { useEffect, useState } from 'react'
import { UserRound, LogOut, X, ShieldCheck } from 'lucide-react'

export default function AccountControls({ language = 'en' }) {
    const isRu = language === 'ru'

    const [user, setUser] = useState(null)
    const [csrfToken, setCsrfToken] = useState('')
    const [modalOpen, setModalOpen] = useState(false)
    const [mode, setMode] = useState('login')
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [loading, setLoading] = useState(true)
    const [submitting, setSubmitting] = useState(false)
    const [error, setError] = useState('')

    useEffect(() => {
        let cancelled = false

        async function initialize() {
            try {
                const csrfResponse = await fetch('/api/auth/csrf', {
                    credentials: 'include'
                })
                const csrfData = await csrfResponse.json()

                if (!csrfResponse.ok) {
                    throw new Error('Unable to initialize session')
                }

                const meResponse = await fetch('/api/auth/me', {
                    credentials: 'include'
                })
                const meData = await meResponse.json()

                if (!cancelled) {
                    setCsrfToken(csrfData.csrf_token || '')
                    setUser(meData.authenticated ? meData.user : null)
                }
            } catch {
                if (!cancelled) {
                    setError(
                        isRu
                            ? 'Не удалось подключиться к серверу'
                            : 'Unable to connect to the server'
                    )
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
    }, [isRu])

    useEffect(() => {
        if (!modalOpen) return

        function handleKeyDown(event) {
            if (event.key === 'Escape') {
                setModalOpen(false)
            }
        }

        window.addEventListener('keydown', handleKeyDown)

        return () => {
            window.removeEventListener('keydown', handleKeyDown)
        }
    }, [modalOpen])

    async function handleSubmit(event) {
        event.preventDefault()
        setError('')
        setSubmitting(true)

        try {
            let token = csrfToken

            if (!token) {
                const csrfResponse = await fetch('/api/auth/csrf', {
                    credentials: 'include'
                })
                const csrfData = await csrfResponse.json()

                if (!csrfResponse.ok || !csrfData.csrf_token) {
                    throw new Error(
                        isRu
                            ? 'Не удалось создать защищённую сессию'
                            : 'Unable to initialize a secure session'
                    )
                }

                token = csrfData.csrf_token
                setCsrfToken(token)
            }

            const endpoint = mode === 'login'
                ? '/api/auth/login'
                : '/api/auth/register'

            const response = await fetch(endpoint, {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-Token': token
                },
                body: JSON.stringify({ email, password })
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(
                    data.error || (
                        isRu
                            ? 'Не удалось выполнить запрос'
                            : 'Request failed'
                    )
                )
            }

            setUser(data.user)
            setCsrfToken(data.csrf_token || token)
            setPassword('')
            setEmail('')
            setError('')
            setModalOpen(false)
        } catch (requestError) {
            setError(requestError.message)
        } finally {
            setSubmitting(false)
        }
    }

    async function handleLogout() {
        setError('')
        setSubmitting(true)

        try {
            const response = await fetch('/api/auth/logout', {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'X-CSRF-Token': csrfToken
                }
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(
                    data.error || (
                        isRu
                            ? 'Не удалось выйти из аккаунта'
                            : 'Unable to log out'
                    )
                )
            }

            setUser(null)
            setCsrfToken('')
            setModalOpen(false)
            setMode('login')
        } catch (requestError) {
            setError(requestError.message)
        } finally {
            setSubmitting(false)
        }
    }

    function openModal(nextMode = 'login') {
        setMode(nextMode)
        setError('')
        setModalOpen(true)
    }

    return (
        <>
            <div className="account-controls">
                <button
                    className="account-button"
                    type="button"
                    onClick={() => openModal(user ? 'account' : 'login')}
                    disabled={loading}
                >
                    <UserRound size={17} />
                    <span>
                        {loading
                            ? '...'
                            : user
                                ? (isRu ? 'Аккаунт' : 'Account')
                                : (isRu ? 'Войти' : 'Sign in')}
                    </span>
                </button>
            </div>

            {modalOpen && (
                <div
                    className="account-overlay"
                    onMouseDown={(event) => {
                        if (event.target === event.currentTarget) {
                            setModalOpen(false)
                        }
                    }}
                >
                    <section
                        className="account-modal"
                        role="dialog"
                        aria-modal="true"
                        aria-labelledby="account-modal-title"
                    >
                        <button
                            className="account-close"
                            type="button"
                            onClick={() => setModalOpen(false)}
                            aria-label={isRu ? 'Закрыть' : 'Close'}
                        >
                            <X size={20} />
                        </button>

                        {user ? (
                            <div className="account-profile">
                                <div className="account-icon">
                                    {user.role === 'admin'
                                        ? <ShieldCheck size={27} />
                                        : <UserRound size={27} />}
                                </div>

                                <span className="account-eyebrow">
                                    HERO VERSE ACCOUNT
                                </span>

                                <h2 id="account-modal-title">
                                    {isRu ? 'Ваш аккаунт' : 'Your account'}
                                </h2>

                                <p className="account-email">{user.email}</p>

                                <span className="account-role">
                                    {user.role === 'admin'
                                        ? 'ADMINISTRATOR'
                                        : 'MEMBER'}
                                </span>

                                {error && (
                                    <p className="account-error">{error}</p>
                                )}

                                <button
                                    className="account-submit account-logout"
                                    type="button"
                                    onClick={handleLogout}
                                    disabled={submitting}
                                >
                                    <LogOut size={17} />
                                    {submitting
                                        ? '...'
                                        : (isRu ? 'Выйти' : 'Log out')}
                                </button>
                            </div>
                        ) : (
                            <>
                                <div className="account-icon">
                                    <UserRound size={27} />
                                </div>

                                <span className="account-eyebrow">
                                    HERO VERSE MEMBERS
                                </span>

                                <h2 id="account-modal-title">
                                    {mode === 'login'
                                        ? (isRu ? 'С возвращением' : 'Welcome back')
                                        : (isRu ? 'Создать аккаунт' : 'Create account')}
                                </h2>

                                <p className="account-description">
                                    {mode === 'login'
                                        ? (isRu
                                            ? 'Войдите, чтобы пользоваться личной библиотекой.'
                                            : 'Sign in to access your personal library.')
                                        : (isRu
                                            ? 'Зарегистрируйтесь, чтобы сохранять персонажей и комиксы.'
                                            : 'Create an account to save characters and comics.')}
                                </p>

                                <form
                                    className="account-form"
                                    onSubmit={handleSubmit}
                                >
                                    <label htmlFor="account-email">
                                        EMAIL
                                    </label>

                                    <input
                                        id="account-email"
                                        type="email"
                                        value={email}
                                        onChange={(event) => setEmail(event.target.value)}
                                        placeholder="you@example.com"
                                        autoComplete="email"
                                        maxLength={255}
                                        required
                                    />

                                    <label htmlFor="account-password">
                                        {isRu ? 'ПАРОЛЬ' : 'PASSWORD'}
                                    </label>

                                    <input
                                        id="account-password"
                                        type="password"
                                        value={password}
                                        onChange={(event) => setPassword(event.target.value)}
                                        placeholder="••••••••"
                                        autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                                        minLength={8}
                                        maxLength={128}
                                        required
                                    />

                                    {error && (
                                        <p className="account-error">{error}</p>
                                    )}

                                    <button
                                        className="account-submit"
                                        type="submit"
                                        disabled={submitting}
                                    >
                                        {submitting
                                            ? '...'
                                            : mode === 'login'
                                                ? (isRu ? 'Войти в аккаунт' : 'Sign in')
                                                : (isRu ? 'Зарегистрироваться' : 'Create account')}
                                    </button>
                                </form>

                                <div className="account-switch">
                                    {mode === 'login'
                                        ? (isRu ? 'Ещё нет аккаунта?' : "Don't have an account?")
                                        : (isRu ? 'Уже есть аккаунт?' : 'Already have an account?')}

                                    <button
                                        type="button"
                                        onClick={() => {
                                            setMode(mode === 'login' ? 'register' : 'login')
                                            setError('')
                                        }}
                                    >
                                        {mode === 'login'
                                            ? (isRu ? 'Регистрация' : 'Sign up')
                                            : (isRu ? 'Войти' : 'Sign in')}
                                    </button>
                                </div>
                            </>
                        )}
                    </section>
                </div>
            )}
        </>
    )
}

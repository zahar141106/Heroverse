
import { useEffect, useState } from 'react'
import {
    ArrowLeft,
    ChevronLeft,
    ChevronRight,
    ShieldCheck,
    UserRound,
    UserX,
    Trash2,
    RefreshCw
} from 'lucide-react'

const PER_PAGE = 50

export default function AdminUsers({ language = 'en' }) {
    const isRu = language === 'ru'

    const [access, setAccess] = useState('checking')
    const [currentUserId, setCurrentUserId] = useState(null)
    const [csrfToken, setCsrfToken] = useState('')
    const [users, setUsers] = useState([])
    const [pagination, setPagination] = useState({
        page: 1,
        per_page: PER_PAGE,
        total: 0,
        pages: 1
    })
    const [page, setPage] = useState(1)
    const [refreshKey, setRefreshKey] = useState(0)
    const [loading, setLoading] = useState(false)
    const [actionId, setActionId] = useState(null)
    const [error, setError] = useState('')
    const [notice, setNotice] = useState('')

    const text = {
        title: isRu ? 'Управление пользователями' : 'User management',
        subtitle: isRu
            ? 'Учетные записи и права доступа HERO VERSE'
            : 'HERO VERSE accounts and access permissions',
        users: isRu ? 'ПОЛЬЗОВАТЕЛИ' : 'USERS',
        total: isRu ? 'Всего аккаунтов' : 'Total accounts',
        email: 'EMAIL',
        role: isRu ? 'РОЛЬ' : 'ROLE',
        status: isRu ? 'СТАТУС' : 'STATUS',
        registered: isRu ? 'РЕГИСТРАЦИЯ' : 'REGISTERED',
        actions: isRu ? 'ДЕЙСТВИЯ' : 'ACTIONS',
        admin: isRu ? 'Администратор' : 'Administrator',
        member: isRu ? 'Пользователь' : 'Member',
        active: isRu ? 'Активен' : 'Active',
        blocked: isRu ? 'Заблокирован' : 'Blocked',
        block: isRu ? 'Заблокировать' : 'Block',
        unblock: isRu ? 'Разблокировать' : 'Unblock',
        delete: isRu ? 'Удалить' : 'Delete',
        you: isRu ? 'Вы' : 'You',
        previous: isRu ? 'Назад' : 'Previous',
        next: isRu ? 'Далее' : 'Next',
        page: isRu ? 'Страница' : 'Page',
        of: isRu ? 'из' : 'of',
        loading: isRu ? 'Загрузка пользователей...' : 'Loading users...',
        empty: isRu ? 'Пользователи не найдены.' : 'No users found.',
        checking: isRu ? 'Проверка доступа...' : 'Checking access...',
        unauthorized: isRu
            ? 'Для просмотра страницы необходимо войти в аккаунт.'
            : 'You need to sign in to access this page.',
        forbidden: isRu
            ? 'Доступ разрешен только администраторам.'
            : 'Only administrators can access this page.',
        back: isRu ? 'В архив' : 'Back to archive',
        retry: isRu ? 'Повторить' : 'Retry',
        deleteConfirm: isRu
            ? 'Удалить этого пользователя? Это действие нельзя отменить.'
            : 'Delete this user? This action cannot be undone.',
        roleUpdated: isRu ? 'Роль пользователя обновлена.' : 'User role updated.',
        statusUpdated: isRu ? 'Статус пользователя обновлен.' : 'User status updated.',
        userDeleted: isRu ? 'Пользователь удален.' : 'User deleted.',
        loadError: isRu
            ? 'Не удалось загрузить пользователей.'
            : 'Failed to load users.',
        actionError: isRu
            ? 'Не удалось выполнить действие.'
            : 'Failed to complete the action.'
    }

    useEffect(() => {
        let cancelled = false

        async function initialize() {
            try {
                const csrfResponse = await fetch('/api/auth/csrf', {
                    credentials: 'include'
                })

                const csrfData = await csrfResponse.json()

                if (!csrfResponse.ok || !csrfData.csrf_token) {
                    throw new Error('Unable to initialize secure session')
                }

                const meResponse = await fetch('/api/auth/me', {
                    credentials: 'include'
                })

                const meData = await meResponse.json()

                if (!meResponse.ok) {
                    throw new Error('Unable to verify account')
                }

                if (cancelled) return

                setCsrfToken(csrfData.csrf_token)

                if (!meData.authenticated) {
                    setAccess('unauthorized')
                    return
                }

                if (meData.user?.role !== 'admin') {
                    setAccess('forbidden')
                    return
                }

                setCurrentUserId(meData.user.id)
                setAccess('admin')
            } catch {
                if (!cancelled) {
                    setError(
                        isRu
                            ? 'Не удалось проверить доступ к панели.'
                            : 'Unable to verify access to the admin panel.'
                    )
                    setAccess('error')
                }
            }
        }

        initialize()

        return () => {
            cancelled = true
        }
    }, [isRu])

    useEffect(() => {
        if (access !== 'admin' || !csrfToken) return

        const controller = new AbortController()

        async function loadUsers() {
            try {
                setLoading(true)
                setError('')
                setNotice('')

                const response = await fetch(
                    `/api/admin/users?page=${page}&per_page=${PER_PAGE}`,
                    {
                        credentials: 'include',
                        signal: controller.signal
                    }
                )

                const data = await response.json()

                if (!response.ok) {
                    throw new Error(data.error || text.loadError)
                }

                setUsers(data.users || [])
                setPagination(data.pagination || {
                    page,
                    per_page: PER_PAGE,
                    total: 0,
                    pages: 1
                })
            } catch (requestError) {
                if (requestError.name !== 'AbortError') {
                    setError(requestError.message || text.loadError)
                }
            } finally {
                if (!controller.signal.aborted) {
                    setLoading(false)
                }
            }
        }

        loadUsers()

        return () => controller.abort()
    }, [access, csrfToken, page, refreshKey])

    async function updateUser(userId, changes) {
        setActionId(userId)
        setError('')
        setNotice('')

        try {
            const response = await fetch(`/api/admin/users/${userId}`, {
                method: 'PATCH',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-Token': csrfToken
                },
                body: JSON.stringify(changes)
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.error || text.actionError)
            }

            if (data.user) {
                setUsers(current => current.map(user => (
                    user.id === userId ? data.user : user
                )))
            } else {
                setRefreshKey(value => value + 1)
            }

            setNotice(
                Object.hasOwn(changes, 'role')
                    ? text.roleUpdated
                    : text.statusUpdated
            )
        } catch (requestError) {
            setError(requestError.message || text.actionError)
        } finally {
            setActionId(null)
        }
    }

    async function deleteUser(user) {
        if (!window.confirm(text.deleteConfirm)) return

        setActionId(user.id)
        setError('')
        setNotice('')

        try {
            const response = await fetch(`/api/admin/users/${user.id}`, {
                method: 'DELETE',
                credentials: 'include',
                headers: {
                    'X-CSRF-Token': csrfToken
                }
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.error || text.actionError)
            }

            const nextTotal = Math.max(0, pagination.total - 1)
            const nextPages = Math.max(1, Math.ceil(nextTotal / PER_PAGE))

            setUsers(current => current.filter(item => item.id !== user.id))
            setPagination(current => ({
                ...current,
                total: nextTotal,
                pages: nextPages
            }))

            if (page > nextPages) {
                setPage(nextPages)
            }

            setNotice(text.userDeleted)
        } catch (requestError) {
            setError(requestError.message || text.actionError)
        } finally {
            setActionId(null)
        }
    }

    function formatDate(value) {
        if (!value) return '—'

        const date = new Date(value)

        if (Number.isNaN(date.getTime())) return '—'

        return new Intl.DateTimeFormat(isRu ? 'ru-RU' : 'en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        }).format(date)
    }

    function renderMessage(message) {
        return (
            <div className="admin-access-message">
                <ShieldCheck size={30} />
                <p>{message}</p>
                <a href="/">{text.back}</a>
            </div>
        )
    }

    if (access === 'checking') {
        return (
            <div className="app admin-users-page">
                <div className="admin-page-status">{text.checking}</div>
            </div>
        )
    }

    if (access === 'unauthorized') {
        return (
            <div className="app admin-users-page">
                {renderMessage(text.unauthorized)}
            </div>
        )
    }

    if (access === 'forbidden') {
        return (
            <div className="app admin-users-page">
                {renderMessage(text.forbidden)}
            </div>
        )
    }

    if (access === 'error') {
        return (
            <div className="app admin-users-page">
                {renderMessage(error)}
            </div>
        )
    }

    return (
        <div className="app admin-users-page">
            <header className="header">
                <a className="logo" href="/">
                    HERO<span>VERSE</span>
                </a>

                <div className="header-center">
                    <span className="header-indicator" />
                    {text.users}
                </div>

                <button
                    className="language-button"
                    onClick={() => window.dispatchEvent(
                        new CustomEvent('heroverse-language-toggle')
                    )}
                    aria-label={language === 'en' ? 'Switch to Russian' : 'Switch to English'}
                >
                    {language.toUpperCase()}
                </button>

                <a className="admin-back-link" href="/">
                    <ArrowLeft size={16} />
                    {text.back}
                </a>
            </header>

            <main className="admin-users-main">
                <div className="admin-users-heading">
                    <div>
                        <span className="admin-users-eyebrow">
                            HERO VERSE / ADMINISTRATION
                        </span>
                        <h1>{text.title}</h1>
                        <p>{text.subtitle}</p>
                    </div>

                    <div className="admin-users-total">
                        <span>{text.total}</span>
                        <strong>{pagination.total}</strong>
                    </div>
                </div>

                {error && (
                    <div className="admin-message admin-message-error" role="alert">
                        {error}
                        <button
                            type="button"
                            onClick={() => setRefreshKey(value => value + 1)}
                        >
                            {text.retry}
                        </button>
                    </div>
                )}

                {notice && (
                    <div className="admin-message admin-message-success" role="status">
                        {notice}
                    </div>
                )}

                <section className="admin-users-panel">
                    <div className="admin-users-panel-heading">
                        <div>
                            <span className="admin-users-eyebrow">
                                HERO VERSE / DATABASE
                            </span>
                            <h2>{text.users}</h2>
                        </div>

                        <button
                            className="admin-refresh-button"
                            type="button"
                            onClick={() => setRefreshKey(value => value + 1)}
                            disabled={loading}
                            aria-label={text.retry}
                        >
                            <RefreshCw size={17} />
                        </button>
                    </div>

                    {loading ? (
                        <div className="admin-page-status">{text.loading}</div>
                    ) : users.length === 0 ? (
                        <div className="admin-page-status">{text.empty}</div>
                    ) : (
                        <div className="admin-table-wrapper">
                            <table className="admin-users-table">
                                <thead>
                                    <tr>
                                        <th>{text.email}</th>
                                        <th>{text.role}</th>
                                        <th>{text.status}</th>
                                        <th>{text.registered}</th>
                                        <th>{text.actions}</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {users.map(user => {
                                        const isSelf = user.id === currentUserId

                                        return (
                                            <tr key={user.id}>
                                                <td>
                                                    <div className="admin-user-email">
                                                        <span className="admin-user-avatar">
                                                            <UserRound size={17} />
                                                        </span>
                                                        <div>
                                                            <strong>{user.email}</strong>
                                                            <span>
                                                                ID: {user.id}
                                                                {isSelf && ` · ${text.you}`}
                                                            </span>
                                                        </div>
                                                    </div>
                                                </td>

                                                <td>
                                                    <select
                                                        className="admin-role-select"
                                                        value={user.role}
                                                        disabled={isSelf || actionId === user.id}
                                                        onChange={event => updateUser(
                                                            user.id,
                                                            { role: event.target.value }
                                                        )}
                                                        aria-label={`${text.role}: ${user.email}`}
                                                    >
                                                        <option value="user">{text.member}</option>
                                                        <option value="admin">{text.admin}</option>
                                                    </select>
                                                </td>

                                                <td>
                                                    <span className={`admin-status ${user.is_active ? 'is-active' : 'is-blocked'}`}>
                                                        <span />
                                                        {user.is_active ? text.active : text.blocked}
                                                    </span>
                                                </td>

                                                <td className="admin-date">
                                                    {formatDate(user.created_at)}
                                                </td>

                                                <td>
                                                    <div className="admin-user-actions">
                                                        <button
                                                            className="admin-action-button"
                                                            type="button"
                                                            disabled={isSelf || actionId === user.id}
                                                            onClick={() => updateUser(
                                                                user.id,
                                                                { is_active: !user.is_active }
                                                            )}
                                                            title={user.is_active ? text.block : text.unblock}
                                                            aria-label={`${user.is_active ? text.block : text.unblock}: ${user.email}`}
                                                        >
                                                            <UserX size={16} />
                                                        </button>

                                                        <button
                                                            className="admin-action-button is-danger"
                                                            type="button"
                                                            disabled={isSelf || actionId === user.id}
                                                            onClick={() => deleteUser(user)}
                                                            title={text.delete}
                                                            aria-label={`${text.delete}: ${user.email}`}
                                                        >
                                                            <Trash2 size={16} />
                                                        </button>
                                                    </div>
                                                </td>
                                            </tr>
                                        )
                                    })}
                                </tbody>
                            </table>
                        </div>
                    )}

                    <div className="admin-pagination">
                        <span>
                            {text.page} {pagination.page} {text.of} {Math.max(1, pagination.pages)}
                        </span>

                        <div>
                            <button
                                type="button"
                                onClick={() => setPage(current => Math.max(1, current - 1))}
                                disabled={page <= 1 || loading}
                                aria-label={text.previous}
                            >
                                <ChevronLeft size={18} />
                            </button>

                            <button
                                type="button"
                                onClick={() => setPage(current => Math.min(pagination.pages, current + 1))}
                                disabled={page >= pagination.pages || loading}
                                aria-label={text.next}
                            >
                                <ChevronRight size={18} />
                            </button>
                        </div>
                    </div>
                </section>
            </main>
        </div>
    )
}

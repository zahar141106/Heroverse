import { useEffect, useRef, useState } from 'react'
import {
    RotateCcw,
    Menu,
    ArrowDown,
    ExternalLink,
    Cpu,
    Zap,
    Globe,
    Calendar,
    Shield
} from 'lucide-react'
import CharacterViewer from './components/CharacterViewer'

const factIcons = {
    genius: Cpu,
    'arc-reactor': Zap,
    'stark-industries': Shield
}

const translations = {
    en: {
        archive: 'CHARACTER ARCHIVE',
        menu: 'Open menu',
        archiveError: 'CHARACTER ARCHIVE ERROR',
        unavailable: 'CHARACTER ARCHIVE IS UNAVAILABLE',
        universe: 'MARVEL UNIVERSE',
        heroEyebrow: 'THE MAN BEHIND THE ARMOR',
        defaultTagline: 'GENIUS. BILLIONAIRE. INVENTOR. HERO.',
        drag: 'DRAG TO ROTATE',
        scroll: 'SCROLL TO EXPLORE',
        fullName: 'ANTHONY EDWARD STARK',
        industries: 'STARK INDUSTRIES · EST. 1940',
        discover: 'SCROLL TO DISCOVER',
        beginning: '01 / THE BEGINNING',
        originalArmor: 'THE ORIGINAL ARMOR',
        man: '02 / THE MAN',
        multiverse: '03 / THE MULTIVERSE',
        legacy: '04 / THE LEGACY',
        archive: '05 / THE ARCHIVE',
        exploreComics: 'EXPLORE MARVEL COMICS',
        footer: 'THE STORY OF TONY STARK',
        endFile: 'END OF FILE — 001'
    },
    ru: {
        archive: 'АРХИВ ПЕРСОНАЖЕЙ',
        menu: 'Открыть меню',
        archiveError: 'ОШИБКА АРХИВА ПЕРСОНАЖЕЙ',
        unavailable: 'АРХИВ ПЕРСОНАЖЕЙ НЕДОСТУПЕН',
        universe: 'ВСЕЛЕННАЯ MARVEL',
        heroEyebrow: 'ЧЕЛОВЕК ЗА БРОНЁЙ',
        defaultTagline: 'ГЕНИЙ. МИЛЛИАРДЕР. ИЗОБРЕТАТЕЛЬ. ГЕРОЙ.',
        drag: 'ВРАЩАЙТЕ МОДЕЛЬ',
        scroll: 'ПРОКРУЧИВАЙТЕ СТРАНИЦУ',
        fullName: 'ЭНТОНИ ЭДВАРД СТАРК',
        industries: 'STARK INDUSTRIES · ОСНОВАНА В 1940',
        discover: 'ПРОКРУТИТЕ, ЧТОБЫ УЗНАТЬ',
        beginning: '01 / НАЧАЛО',
        originalArmor: 'ОРИГИНАЛЬНАЯ БРОНЯ',
        man: '02 / ЧЕЛОВЕК',
        multiverse: '03 / МУЛЬТИВСЕЛЕННАЯ',
        legacy: '04 / НАСЛЕДИЕ',
        archive: '05 / АРХИВ',
        exploreComics: 'ИЗУЧИТЬ КОМИКСЫ MARVEL',
        footer: 'ИСТОРИЯ ТОНИ СТАРКА',
        endFile: 'КОНЕЦ ДОСЬЕ — 001'
    }
}

function getSection(sections, key) {
    return sections?.find(section => section.key === key)
}

function getContent(sections, key) {
    return getSection(sections, key)?.content || {}
}

function getYear(date) {
    return date ? date.slice(0, 4) : ''
}

function getUniverseNumber(designation) {
    return designation?.replace(/^Earth-/, '') || ''
}

function SectionHeading({ title }) {
    const words = (title || '').trim().split(/\s+/)
    const splitIndex = Math.max(1, Math.ceil(words.length / 2))

    return (
        <h2>
            {words.slice(0, splitIndex).join(' ')}
            <br />
            <span>{words.slice(splitIndex).join(' ')}</span>
        </h2>
    )
}

function App() {
    const [resetSignal, setResetSignal] = useState(0)
    const [modelReady, setModelReady] = useState(false)
    const [archiveData, setArchiveData] = useState(null)
    const [apiError, setApiError] = useState('')
    const [apiLoading, setApiLoading] = useState(true)
    const [language, setLanguage] = useState(() => {
        const savedLanguage = window.localStorage.getItem('heroverse-language')
        return savedLanguage === 'ru' ? 'ru' : 'en'
    })

    const scrollSectionRef = useRef(null)
    const t = translations[language]

    useEffect(() => {
        window.localStorage.setItem('heroverse-language', language)
    }, [language])

    useEffect(() => {
        const controller = new AbortController()

        async function loadCharacter() {
            try {
                setApiLoading(true)
                setApiError('')

                const response = await fetch(
                    `/api/characters/tony-stark?lang=${language}`,
                    {
                        signal: controller.signal
                    }
                )

                if (!response.ok) {
                    throw new Error(`API request failed: ${response.status}`)
                }

                const data = await response.json()

                if (!data.character) {
                    throw new Error('Character data is missing')
                }

                setArchiveData(data)
            } catch (error) {
                if (error.name !== 'AbortError') {
                    setApiError(error.message || 'Failed to load character archive')
                }
            } finally {
                if (!controller.signal.aborted) {
                    setApiLoading(false)
                }
            }
        }

        loadCharacter()

        return () => controller.abort()
    }, [language])

    const character = archiveData?.character
    const sections = archiveData?.sections || []
    const comics = archiveData?.comics || []
    const universes = archiveData?.universes || []

    const origin = getContent(sections, 'origin')
    const identity = getContent(sections, 'identity')
    const multiverse = getContent(sections, 'multiverse')
    const legacy = getContent(sections, 'legacy')
    const comicsContent = getContent(sections, 'comics')

    const identityFacts = getSection(sections, 'identity')?.facts || []

    const characterName = character?.name || 'TONY STARK'
    const nameParts = characterName.toUpperCase().split(' ')
    const firstName = nameParts.slice(0, -1).join(' ') || characterName
    const lastName = nameParts.length > 1 ? nameParts[nameParts.length - 1] : ''

    return (
        <div className="app">
            <div className={`page-loader ${modelReady && !apiLoading ? 'page-loader-hidden' : ''}`} />

            <header className="header">
                <a className="logo" href="#">
                    HERO<span>VERSE</span>
                </a>

                <div className="header-center">
                    <span className="header-indicator" />
                    {t.archive}
                </div>

                <button
                    className="language-button"
                    onClick={() => setLanguage(value => value === 'en' ? 'ru' : 'en')}
                    aria-label={language === 'en' ? 'Switch to Russian' : 'Switch to English'}
                >
                    {language.toUpperCase()}
                </button>

                <button className="menu-button" aria-label={t.menu}>
                    <Menu size={21} />
                </button>
            </header>

            {apiError && (
                <div className="archive-error" role="alert">
                    {t.archiveError}: {apiError}
                </div>
            )}

            {!apiLoading && !apiError && !archiveData && (
                <div className="archive-error" role="alert">
                    {t.unavailable}
                </div>
            )}

            <section className="character-scroll-section" ref={scrollSectionRef}>
                <main className="character-stage">
                    <div className="stage-vignette" />
                    <div className="stage-grain" />

                    <div className="stage-label">
                        <span>{t.universe}</span>
                        <span>001 — IRON MAN</span>
                    </div>

                    <CharacterViewer
                        resetSignal={resetSignal}
                        onReady={() => setModelReady(true)}
                        scrollSectionRef={scrollSectionRef}
                    />

                    <div className="hero-heading">
                        <span className="hero-eyebrow">{t.heroEyebrow}</span>
                        <h1>
                            {firstName}
                            <br />
                            <span>{lastName}</span>
                        </h1>
                        <p>{character?.tagline?.toUpperCase() || t.defaultTagline}</p>
                    </div>

                    <div className="stage-controls">
                        <button
                            className="reset-button"
                            aria-label="Reset camera"
                            onClick={() => setResetSignal(value => value + 1)}
                        >
                            <RotateCcw size={17} />
                        </button>

                        <div className="viewer-instructions">
                            <span>{t.drag}</span>
                            <span>{t.scroll}</span>
                        </div>
                    </div>

                    <div className="stage-bottom">
                        <span>{t.fullName}</span>
                        <span>{t.industries}</span>
                    </div>

                    <div className="scroll-indicator">
                        <span>{t.discover}</span>
                        <ArrowDown size={16} />
                    </div>
                </main>
            </section>

            {archiveData && (
                <>
                    <section className="story-section origin-section">
                        <div className="section-index">{t.beginning}</div>

                        <div className="story-grid">
                            <div className="story-copy">
                                <span className="section-kicker">
                                    {origin.eyebrow}
                                </span>

                                <SectionHeading title={origin.title} />

                                <div className="story-year">
                                    {getYear(getSection(sections, 'origin')?.display_date) || '1963'}
                                </div>

                                <p>{origin.body}</p>
                                <p>{origin.secondary_body}</p>

                                <div className="comic-reference">
                                    <span>{origin.reference_title}</span>
                                    <strong>{origin.reference_detail?.split('·')[0]?.trim()}</strong>
                                    <span>{origin.reference_detail?.split('·').slice(1).join('·').trim()}</span>
                                </div>
                            </div>

                            <div className="origin-visual">
                                <div className="origin-number">001</div>
                                <div className="origin-caption">
                                    <span>{t.originalArmor}</span>
                                    <span>MARK I</span>
                                </div>
                            </div>
                        </div>
                    </section>

                    <section className="story-section identity-section">
                        <div className="section-index">{t.man}</div>

                        <div className="identity-heading">
                            <span className="section-kicker">
                                {identity.eyebrow}
                            </span>
                            <SectionHeading title={identity.title} />
                        </div>

                        <p className="identity-description">
                            {identity.body}
                        </p>

                        <div className="identity-cards">
                            {identityFacts.map(fact => {
                                const Icon = factIcons[fact.key] || Cpu

                                return (
                                    <article className="identity-card" key={fact.id}>
                                        <Icon size={27} />
                                        <span>
                                            {String(fact.sort_order).padStart(2, '0')} / {fact.content.label}
                                        </span>
                                        <h3>{fact.content.title}</h3>
                                        <p>{fact.content.description}</p>
                                    </article>
                                )
                            })}
                        </div>
                    </section>

                    <section className="story-section multiverse-section">
                        <div className="section-index">{t.multiverse}</div>

                        <span className="section-kicker">
                            {multiverse.eyebrow}
                        </span>

                        <SectionHeading title={multiverse.title} />

                        <div className="universe-list">
                            {universes.map(universe => (
                                <article className="universe-item" key={universe.id}>
                                    <span className="universe-number">
                                        {getUniverseNumber(universe.designation)}
                                    </span>
                                    <div>
                                        <h3>{universe.name}</h3>
                                        <p>{universe.description}</p>
                                    </div>
                                    <Globe size={23} />
                                </article>
                            ))}
                        </div>
                    </section>

                    <section className="story-section legacy-section">
                        <div className="section-index">{t.legacy}</div>

                        <div className="legacy-content">
                            <span className="section-kicker">
                                {legacy.eyebrow}
                            </span>

                            <SectionHeading title={legacy.title} />

                            <div className="legacy-year">
                                {getYear(getSection(sections, 'legacy')?.display_date) || '2019'}
                            </div>

                            <p>{legacy.body}</p>

                            {legacy.secondary_body && (
                                <p>{legacy.secondary_body}</p>
                            )}

                            <div className="legacy-note">
                                <Calendar size={18} />
                                <span>
                                    {legacy.reference_title} · {legacy.reference_detail}
                                </span>
                            </div>
                        </div>
                    </section>

                    <section className="story-section comics-section">
                        <div className="section-index">{t.archive}</div>

                        <span className="section-kicker">
                            {comicsContent.eyebrow}
                        </span>

                        <SectionHeading title={comicsContent.title} />

                        <div className="comics-grid">
                            {comics.map((comic, index) => (
                                <article className="comic-card" key={comic.id}>
                                    <div className="comic-cover">
                                        <img
                                            src={comic.cover_path}
                                            alt={`${comic.title} cover`}
                                            loading="lazy"
                                        />
                                        <span>{String(index + 1).padStart(3, '0')}</span>
                                    </div>

                                    <div className="comic-info">
                                        <span>{comic.tag}</span>
                                        <h3>{comic.title}</h3>
                                        <p>{comic.description}</p>

                                        <div className="comic-footer">
                                            <span>{getYear(comic.publication_date)}</span>
                                            {comic.external_url ? (
                                                <a
                                                    href={comic.external_url}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    aria-label={`Open ${comic.title}`}
                                                >
                                                    <ExternalLink size={16} />
                                                </a>
                                            ) : (
                                                <ExternalLink size={16} />
                                            )}
                                        </div>
                                    </div>
                                </article>
                            ))}
                        </div>

                        <a
                            className="marvel-link"
                            href="https://www.marvel.com/comics"
                            target="_blank"
                            rel="noreferrer"
                        >
                            {t.exploreComics}
                            <ExternalLink size={17} />
                        </a>
                    </section>
                </>
            )}

            <footer className="footer">
                <a className="logo" href="#">
                    HERO<span>VERSE</span>
                </a>
                <span>{t.footer}</span>
                <span>{t.endFile}</span>
            </footer>
        </div>
    )
}

export default App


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
    Shield,
    Radio,
    Activity,
    Building2,
    Atom,
    Fingerprint,
    Network
} from 'lucide-react'
import CharacterViewer from './components/CharacterViewer'
import AccountControls from './components/AccountControls'
import AdminUsers from './components/AdminUsers'
import AdminCharacters from './components/AdminCharacters'

const factIcons = {
    genius: Cpu,
    'arc-reactor': Zap,
    'stark-industries': Building2,
    'spider-powers': Activity,
    'spider-sense': Radio,
    'web-shooters': Network
}

const translations = {
    en: {
        archive: 'CHARACTER ARCHIVE',
        menu: 'Open menu',
        archiveError: 'CHARACTER ARCHIVE ERROR',
        unavailable: 'CHARACTER ARCHIVE IS UNAVAILABLE',
        universe: 'MARVEL UNIVERSE',
        heroEyebrow: 'THE STORY BEHIND THE LEGEND',
        defaultTagline: 'A LEGEND IN THE MAKING.',
        drag: 'DRAG TO ROTATE',
        scroll: 'SCROLL TO EXPLORE',
        discover: 'SCROLL TO DISCOVER',
        beginning: '01 / THE BEGINNING',
        man: '02 / THE PERSON',
        technology: '03 / THE TECHNOLOGY',
        industries: '04 / THE EMPIRE',
        abilities: '03 / THE ABILITIES',
        gadgets: '04 / THE INVENTION',
        multiverse: '05 / THE MULTIVERSE',
        legacy: '06 / THE LEGACY',
        archiveSection: '07 / THE ARCHIVE',
        originalArmor: 'THE BEGINNING',
        exploreComics: 'EXPLORE MARVEL COMICS',
        footer: 'MARVEL CHARACTER ARCHIVE',
        endFile: 'END OF FILE',
        catalogEyebrow: 'EXPLORE THE MARVEL UNIVERSE',
        catalogTitle: 'CHARACTER ARCHIVE',
        catalogDescription: 'Discover the stories, identities and worlds behind legendary characters.',
        explore: 'EXPLORE CHARACTER',
        noCharacters: 'No characters have been added to the archive yet.',
        noCover: 'COVER NOT AVAILABLE',
        noImage: 'IMAGE NOT AVAILABLE',
        loading: 'LOADING ARCHIVE',
        back: 'BACK TO ARCHIVE',
        technologyEyebrow: 'BUILT TO CHANGE THE WORLD',
        technologyTitle: 'POWERED BY INGENUITY',
        industriesEyebrow: 'MORE THAN AN INVENTION',
        industriesTitle: 'AN EMPIRE OF INNOVATION',
        abilitiesEyebrow: 'THE POWER BEHIND THE MASK',
        abilitiesTitle: 'MORE THAN HUMAN',
        gadgetsEyebrow: 'SCIENCE MEETS INSTINCT',
        gadgetsTitle: 'THE WEB-SLINGING INVENTION',
        identityLabel: 'BEHIND THE MASK',
        technologyLabel: 'STARK TECHNOLOGY',
        abilityLabel: 'SPIDER ABILITIES',
        inventionLabel: 'PETER PARKER — INVENTOR',
        archiveNumber: 'ARCHIVE NUMBER'
    },
    ru: {
        archive: 'АРХИВ ПЕРСОНАЖЕЙ',
        menu: 'Открыть меню',
        archiveError: 'ОШИБКА АРХИВА ПЕРСОНАЖЕЙ',
        unavailable: 'АРХИВ ПЕРСОНАЖЕЙ НЕДОСТУПЕН',
        universe: 'ВСЕЛЕННАЯ MARVEL',
        heroEyebrow: 'ИСТОРИЯ, СТОЯЩАЯ ЗА ЛЕГЕНДОЙ',
        defaultTagline: 'ЛЕГЕНДА ТОЛЬКО НАЧИНАЕТСЯ.',
        drag: 'ВРАЩАЙТЕ МОДЕЛЬ',
        scroll: 'ЛИСТАЙТЕ ВНИЗ',
        discover: 'ПРОКРУТИТЕ, ЧТОБЫ УЗНАТЬ',
        beginning: '01 / НАЧАЛО',
        man: '02 / ЛИЧНОСТЬ',
        technology: '03 / ТЕХНОЛОГИИ',
        industries: '04 / ИМПЕРИЯ',
        abilities: '03 / СПОСОБНОСТИ',
        gadgets: '04 / ИЗОБРЕТЕНИЕ',
        multiverse: '05 / МУЛЬТИВСЕЛЕННАЯ',
        legacy: '06 / НАСЛЕДИЕ',
        archiveSection: '07 / АРХИВ',
        originalArmor: 'НАЧАЛО ИСТОРИИ',
        exploreComics: 'ИЗУЧИТЬ КОМИКСЫ MARVEL',
        footer: 'АРХИВ ПЕРСОНАЖЕЙ MARVEL',
        endFile: 'КОНЕЦ ФАЙЛА',
        catalogEyebrow: 'ИССЛЕДУЙТЕ ВСЕЛЕННУЮ MARVEL',
        catalogTitle: 'АРХИВ ПЕРСОНАЖЕЙ',
        catalogDescription: 'Откройте истории, личности и миры легендарных персонажей.',
        explore: 'ОТКРЫТЬ ПЕРСОНАЖА',
        noCharacters: 'В архиве пока нет персонажей.',
        noCover: 'ОБЛОЖКА НЕДОСТУПНА',
        noImage: 'ИЗОБРАЖЕНИЕ НЕДОСТУПНО',
        loading: 'ЗАГРУЗКА АРХИВА',
        back: 'ВЕРНУТЬСЯ В АРХИВ',
        technologyEyebrow: 'ТЕХНОЛОГИИ, МЕНЯЮЩИЕ МИР',
        technologyTitle: 'СИЛА ИНТЕЛЛЕКТА',
        industriesEyebrow: 'БОЛЬШЕ, ЧЕМ ИЗОБРЕТЕНИЕ',
        industriesTitle: 'ИМПЕРИЯ ИННОВАЦИЙ',
        abilitiesEyebrow: 'СИЛА ЗА МАСКОЙ',
        abilitiesTitle: 'ЗА ПРЕДЕЛАМИ ЧЕЛОВЕЧЕСКОГО',
        gadgetsEyebrow: 'НАУКА И ИНСТИНКТ',
        gadgetsTitle: 'ИЗОБРЕТЕНИЕ ПАУТИНЫ',
        identityLabel: 'ЗА МАСКОЙ',
        technologyLabel: 'ТЕХНОЛОГИИ STARK',
        abilityLabel: 'СПОСОБНОСТИ ЧЕЛОВЕКА-ПАУКА',
        inventionLabel: 'ПИТЕР ПАРКЕР — ИЗОБРЕТАТЕЛЬ',
        archiveNumber: 'НОМЕР АРХИВА'
    }
}

function getSection(sections, key) {
    return sections?.find(section => section.key === key)
}

function getContent(sections, key) {
    return getSection(sections, key)?.content || {}
}

function getFact(facts, key) {
    return facts.find(fact => (fact.key || fact.slug) === key)
}

function getFactIcon(fact) {
    return factIcons[fact?.key] || factIcons[fact?.icon] || Cpu
}

function getYear(date) {
    return date ? String(date).slice(0, 4) : ''
}

function getUniverseNumber(designation) {
    return designation?.replace(/^Earth-/i, '') || ''
}

function SectionHeading({ title }) {
    const words = (title || '').trim().split(/\s+/).filter(Boolean)
    const splitIndex = Math.max(1, Math.ceil(words.length / 2))

    return (
        <h2>
            {words.slice(0, splitIndex).join(' ')}
            {words.length > 1 && (
                <>
                    <br />
                    <span>{words.slice(splitIndex).join(' ')}</span>
                </>
            )}
        </h2>
    )
}

function FactCard({ fact, index, className = '' }) {
    if (!fact) return null

    const Icon = getFactIcon(fact)
    const content = fact.content || {}

    return (
        <article className={`identity-card ${className}`}>
            <Icon size={27} />
            <span>
                {String(fact.sort_order || index + 1).padStart(2, '0')} / {content.label}
            </span>
            <h3>{content.title}</h3>
            <p>{content.description}</p>
        </article>
    )
}

function FactFeature({ fact, label, index = 1, className = '' }) {
    if (!fact) return null

    const Icon = getFactIcon(fact)
    const content = fact.content || {}

    return (
        <article className={`fact-feature ${className}`}>
            <div className="fact-feature-visual">
                <span className="fact-feature-number">
                    {String(index).padStart(2, '0')}
                </span>
                <Icon size={58} strokeWidth={1.1} />
                <span className="fact-feature-orbit" />
            </div>

            <div className="fact-feature-copy">
                <span className="section-kicker">{content.label || label}</span>
                <h3>{content.title}</h3>
                <p>{content.description}</p>
            </div>
        </article>
    )
}

function Catalog({ language, t, characters, loading, error }) {
    return (
        <div className="app catalog-page">
            <header className="header">
                <a className="logo" href="/">
                    HERO<span>VERSE</span>
                </a>

                <div className="header-center">
                    <span className="header-indicator" />
                    {t.archive}
                </div>

                <button
                    className="language-button"
                    onClick={() => window.dispatchEvent(new CustomEvent('heroverse-language-toggle'))}
                    aria-label={language === 'en' ? 'Switch to Russian' : 'Switch to English'}
                >
                    {language.toUpperCase()}
                </button>

                <AccountControls language={language} />

                <button className="menu-button" aria-label={t.menu}>
                    <Menu size={21} />
                </button>
            </header>

            <main className="catalog-main">
                <div className="catalog-heading">
                    <span className="catalog-eyebrow">{t.catalogEyebrow}</span>
                    <h1>{t.catalogTitle}</h1>
                    <p>{t.catalogDescription}</p>
                </div>

                {loading && <div className="catalog-status">{t.loading}</div>}

                {error && (
                    <div className="archive-error" role="alert">
                        {t.archiveError}: {error}
                    </div>
                )}

                {!loading && !error && characters.length === 0 && (
                    <div className="catalog-status">{t.noCharacters}</div>
                )}

                {!loading && !error && characters.length > 0 && (
                    <div className="catalog-grid">
                        {characters.map((character, index) => (
                            <a
                                className="catalog-card"
                                href={`/characters/${character.slug}`}
                                key={character.id}
                            >
                                <div className="catalog-card-visual">
                                    {character.image_path ? (
                                        <img
                                            src={character.image_path}
                                            alt={character.name}
                                            loading="lazy"
                                        />
                                    ) : (
                                        <div className="catalog-card-placeholder">
                                            <span>{String(index + 1).padStart(3, '0')}</span>
                                            <strong>
                                                {character.name?.split(' ').map(part => part[0]).join('').slice(0, 2)}
                                            </strong>
                                        </div>
                                    )}

                                    <span className="catalog-card-number">
                                        {String(index + 1).padStart(3, '0')}
                                    </span>
                                </div>

                                <div className="catalog-card-info">
                                    <div>
                                        <span>{character.alias || t.archive}</span>
                                        <h2>{character.name}</h2>
                                    </div>
                                    <span className="catalog-card-arrow">
                                        <ExternalLink size={18} />
                                    </span>
                                </div>

                                <span className="catalog-card-action">{t.explore}</span>
                            </a>
                        ))}
                    </div>
                )}
            </main>

            <footer className="footer">
                <a className="logo" href="/">
                    HERO<span>VERSE</span>
                </a>
                <span>{t.footer}</span>
                <span>MARVEL UNIVERSE</span>
            </footer>
        </div>
    )
}

function OriginSection({ character, origin, t }) {
    return (
        <section className="story-section origin-section">
            <div className="section-index">{t.beginning}</div>

            <div className="story-grid">
                <div className="story-copy">
                    <span className="section-kicker">{origin.eyebrow}</span>
                    <SectionHeading title={origin.title} />

                    <div className="story-year">
                        {getYear(origin.display_date)}
                    </div>

                    <p>{origin.body}</p>
                    {origin.secondary_body && <p>{origin.secondary_body}</p>}

                    {(origin.reference_title || origin.reference_detail) && (
                        <div className="comic-reference">
                            <span>{origin.reference_title}</span>
                            <strong>{origin.reference_detail?.split('·')[0]?.trim()}</strong>
                            <span>{origin.reference_detail?.split('·').slice(1).join('·').trim()}</span>
                        </div>
                    )}
                </div>

                <div className="origin-visual">
                    <div className="origin-number">
                        {String(character.id).padStart(3, '0')}
                    </div>
                    <div className="origin-caption">
                        <span>{origin.subtitle || t.originalArmor}</span>
                        <span>{character.alias?.toUpperCase()}</span>
                    </div>
                </div>
            </div>
        </section>
    )
}

function UniverseSection({ multiverse, universes, t }) {
    return (
        <section className="story-section multiverse-section">
            <div className="section-index">{t.multiverse}</div>

            <span className="section-kicker">{multiverse.eyebrow}</span>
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
    )
}

function LegacySection({ legacy, t }) {
    return (
        <section className="story-section legacy-section">
            <div className="section-index">{t.legacy}</div>

            <div className="legacy-content">
                <span className="section-kicker">{legacy.eyebrow}</span>
                <SectionHeading title={legacy.title} />

                <div className="legacy-year">
                    {getYear(legacy.display_date)}
                </div>

                <p>{legacy.body}</p>
                {legacy.secondary_body && <p>{legacy.secondary_body}</p>}

                {(legacy.reference_title || legacy.reference_detail) && (
                    <div className="legacy-note">
                        <Calendar size={18} />
                        <span>
                            {legacy.reference_title} {legacy.reference_detail && `· ${legacy.reference_detail}`}
                        </span>
                    </div>
                )}
            </div>
        </section>
    )
}

function ComicsSection({ comicsContent, comics, t }) {
    return (
        <section className="story-section comics-section">
            <div className="section-index">{t.archiveSection}</div>

            <span className="section-kicker">{comicsContent.eyebrow}</span>
            <SectionHeading title={comicsContent.title} />

            <div className="comics-grid">
                {comics.map((comic, index) => (
                    <article className="comic-card" key={comic.id}>
                        <div className="comic-cover">
                            {comic.cover_path ? (
                                <img
                                    src={comic.cover_path}
                                    alt={`${comic.title} cover`}
                                    loading="lazy"
                                />
                            ) : (
                                <div className="comic-cover-placeholder">
                                    <span>{t.noCover}</span>
                                    <strong>{comic.title}</strong>
                                    <small>{comic.publisher}</small>
                                </div>
                            )}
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
    )
}

function TonyComposition({ sections, facts, universes, comics, character, t }) {
    const origin = getContent(sections, 'origin')
    const identity = getContent(sections, 'identity')
    const multiverse = getContent(sections, 'multiverse')
    const legacy = getContent(sections, 'legacy')
    const comicsContent = getContent(sections, 'comics')

    const genius = getFact(facts, 'genius')
    const reactor = getFact(facts, 'arc-reactor')
    const industries = getFact(facts, 'stark-industries')

    return (
        <div className="character-composition tony-composition">
            {getSection(sections, 'origin') && (
                <OriginSection character={character} origin={origin} t={t} />
            )}

            {getSection(sections, 'identity') && (
                <section className="story-section identity-section tony-identity-section">
                    <div className="section-index">{t.man}</div>

                    <div className="identity-heading">
                        <span className="section-kicker">{identity.eyebrow}</span>
                        <SectionHeading title={identity.title} />
                    </div>

                    <div className="tony-identity-layout">
                        <p className="identity-description">{identity.body}</p>
                        <FactCard fact={genius} index={1} className="tony-genius-card" />
                    </div>
                </section>
            )}

            {(reactor || industries) && (
                <section className="story-section character-feature-section tony-technology-section">
                    <div className="section-index">{t.technology}</div>

                    <div className="feature-section-heading">
                        <span className="section-kicker">{t.technologyEyebrow}</span>
                        <SectionHeading title={t.technologyTitle} />
                    </div>

                    <div className="fact-feature-grid">
                        <FactFeature
                            fact={reactor}
                            label={t.technologyLabel}
                            index={1}
                            className="reactor-feature"
                        />
                        <FactFeature
                            fact={industries}
                            label={t.industriesEyebrow}
                            index={2}
                            className="industries-feature"
                        />
                    </div>
                </section>
            )}

            {getSection(sections, 'multiverse') && (
                <UniverseSection multiverse={multiverse} universes={universes} t={t} />
            )}

            {getSection(sections, 'legacy') && (
                <LegacySection legacy={legacy} t={t} />
            )}

            {getSection(sections, 'comics') && (
                <ComicsSection comicsContent={comicsContent} comics={comics} t={t} />
            )}
        </div>
    )
}

function SpiderManComposition({ sections, facts, universes, comics, character, t }) {
    const origin = getContent(sections, 'origin')
    const identity = getContent(sections, 'identity')
    const multiverse = getContent(sections, 'multiverse')
    const legacy = getContent(sections, 'legacy')
    const comicsContent = getContent(sections, 'comics')

    const powers = getFact(facts, 'spider-powers')
    const spiderSense = getFact(facts, 'spider-sense')
    const webShooters = getFact(facts, 'web-shooters')

    return (
        <div className="character-composition spider-composition">
            {getSection(sections, 'origin') && (
                <OriginSection character={character} origin={origin} t={t} />
            )}

            {getSection(sections, 'identity') && (
                <section className="story-section identity-section spider-identity-section">
                    <div className="section-index">{t.man}</div>

                    <div className="spider-identity-layout">
                        <div className="spider-identity-heading">
                            <span className="section-kicker">{t.identityLabel}</span>
                            <SectionHeading title={identity.title} />
                        </div>

                        <div className="spider-identity-copy">
                            <span className="section-kicker">{identity.eyebrow}</span>
                            <p>{identity.body}</p>
                        </div>
                    </div>

                    <div className="spider-identity-stamp">
                        <Fingerprint size={19} />
                        <span>{character.name?.toUpperCase()}</span>
                        <span>{t.identityLabel}</span>
                    </div>
                </section>
            )}

            {(powers || spiderSense) && (
                <section className="story-section character-feature-section spider-abilities-section">
                    <div className="section-index">{t.abilities}</div>

                    <div className="feature-section-heading">
                        <span className="section-kicker">{t.abilitiesEyebrow}</span>
                        <SectionHeading title={t.abilitiesTitle} />
                    </div>

                    <div className="spider-abilities-grid">
                        <FactFeature
                            fact={powers}
                            label={t.abilityLabel}
                            index={1}
                            className="spider-power-feature"
                        />
                        <FactFeature
                            fact={spiderSense}
                            label={t.abilityLabel}
                            index={2}
                            className="spider-sense-feature"
                        />
                    </div>
                </section>
            )}

            {webShooters && (
                <section className="story-section spider-gadgets-section">
                    <div className="section-index">{t.gadgets}</div>

                    <div className="spider-gadgets-layout">
                        <div className="spider-gadgets-visual">
                            <div className="web-orbit web-orbit-one" />
                            <div className="web-orbit web-orbit-two" />
                            <div className="web-orbit web-orbit-three" />
                            <Network size={74} strokeWidth={1} />
                            <span>01 — INVENTION</span>
                        </div>

                        <div className="spider-gadgets-copy">
                            <span className="section-kicker">{t.gadgetsEyebrow}</span>
                            <SectionHeading title={t.gadgetsTitle} />
                            <FactFeature
                                fact={webShooters}
                                label={t.inventionLabel}
                                index={3}
                                className="web-shooters-feature"
                            />
                        </div>
                    </div>
                </section>
            )}

            {getSection(sections, 'multiverse') && (
                <UniverseSection multiverse={multiverse} universes={universes} t={t} />
            )}

            {getSection(sections, 'legacy') && (
                <LegacySection legacy={legacy} t={t} />
            )}

            {getSection(sections, 'comics') && (
                <ComicsSection comicsContent={comicsContent} comics={comics} t={t} />
            )}
        </div>
    )
}

function CharacterPage({ language, setLanguage, t, slug }) {
    const [resetSignal, setResetSignal] = useState(0)
    const [modelReady, setModelReady] = useState(false)
    const [archiveData, setArchiveData] = useState(null)
    const [apiError, setApiError] = useState('')
    const [apiLoading, setApiLoading] = useState(true)

    const scrollSectionRef = useRef(null)

    useEffect(() => {
        const controller = new AbortController()
        const hasExistingData = Boolean(archiveData)

        async function loadCharacter() {
            try {
                if (!hasExistingData) {
                    setApiLoading(true)
                }

                setApiError('')

                const response = await fetch(
                    `/api/characters/${encodeURIComponent(slug)}?lang=${language}`,
                    { signal: controller.signal }
                )

                if (!response.ok) {
                    throw new Error(
                        response.status === 404
                            ? 'Character not found'
                            : `API request failed: ${response.status}`
                    )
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
    }, [slug, language])

    const character = archiveData?.character
    const sections = archiveData?.sections || []
    const comics = archiveData?.comics || []
    const universes = archiveData?.universes || []
    const facts = getSection(sections, 'identity')?.facts || []

    const characterName = character?.name || 'HERO'
    const nameParts = characterName.toUpperCase().split(' ')
    const firstName = nameParts.slice(0, -1).join(' ') || characterName
    const lastName = nameParts.length > 1 ? nameParts[nameParts.length - 1] : ''
    const isSpiderMan = character?.slug === 'spider-man'

    return (
        <div className={`app character-page ${isSpiderMan ? 'spider-page' : 'tony-page'}`}>
            <div className={`page-loader ${modelReady ? 'page-loader-hidden' : ''}`} />

            <header className="header">
                <a className="logo" href="/">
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

                <AccountControls language={language} />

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

            {archiveData && (
                <>
                    <section className="character-scroll-section" ref={scrollSectionRef}>
                        <main className="character-stage">
                            <div className="stage-vignette" />
                            <div className="stage-grain" />

                            <div className="stage-label">
                                <span>{t.universe}</span>
                                <span>
                                    {String(character.id).padStart(3, '0')} — {character.alias?.toUpperCase() || character.slug.toUpperCase()}
                                </span>
                            </div>

                            <CharacterViewer
                                key={character.slug}
                                modelPath={character.model_path || '/models/iron-man/iron-man.glb'}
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
                                <p>{character.tagline?.toUpperCase() || t.defaultTagline}</p>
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
                                <span>{character.name?.toUpperCase()}</span>
                                <span>{character.alias?.toUpperCase()}</span>
                            </div>

                            <div className="scroll-indicator">
                                <span>{t.discover}</span>
                                <ArrowDown size={16} />
                            </div>
                        </main>
                    </section>

                    {isSpiderMan ? (
                        <SpiderManComposition
                            sections={sections}
                            facts={facts}
                            universes={universes}
                            comics={comics}
                            character={character}
                            t={t}
                        />
                    ) : (
                        <TonyComposition
                            sections={sections}
                            facts={facts}
                            universes={universes}
                            comics={comics}
                            character={character}
                            t={t}
                        />
                    )}
                </>
            )}

            <footer className="footer">
                <a className="logo" href="/">
                    HERO<span>VERSE</span>
                </a>
                <span>{character?.name ? `${character.name.toUpperCase()} ARCHIVE` : t.footer}</span>
                <span>{t.endFile} — {String(character?.id || '').padStart(3, '0')}</span>
            </footer>
        </div>
    )
}

function App() {
    const [language, setLanguage] = useState(() => {
        const savedLanguage = window.localStorage.getItem('heroverse-language')
        return savedLanguage === 'ru' ? 'ru' : 'en'
    })

    const [pathname, setPathname] = useState(window.location.pathname)
    const [characters, setCharacters] = useState([])
    const [catalogLoading, setCatalogLoading] = useState(true)
    const [catalogError, setCatalogError] = useState('')

    const t = translations[language]
    const characterMatch = pathname.match(/^\/characters\/([^/]+)\/?$/)
    const slug = characterMatch ? decodeURIComponent(characterMatch[1]) : null
    const isCatalog = pathname === '/' || pathname === ''
    const isAdminUsers = pathname === '/admin/users' || pathname === '/admin/users/'
    const isAdminCharacters =
        pathname === '/admin/characters' ||
        pathname === '/admin/characters/'

    useEffect(() => {
        window.localStorage.setItem('heroverse-language', language)
    }, [language])

    useEffect(() => {
        const handlePopState = () => setPathname(window.location.pathname)

        window.addEventListener('popstate', handlePopState)

        return () => window.removeEventListener('popstate', handlePopState)
    }, [])

    useEffect(() => {
        if (!isCatalog) return

        const controller = new AbortController()

        async function loadCharacters() {
            try {
                setCatalogLoading(true)
                setCatalogError('')

                const response = await fetch(`/api/characters?lang=${language}`, {
                    signal: controller.signal
                })

                if (!response.ok) {
                    throw new Error(`API request failed: ${response.status}`)
                }

                const data = await response.json()
                setCharacters(data.characters || [])
            } catch (error) {
                if (error.name !== 'AbortError') {
                    setCatalogError(error.message || 'Failed to load character archive')
                }
            } finally {
                if (!controller.signal.aborted) {
                    setCatalogLoading(false)
                }
            }
        }

        loadCharacters()

        return () => controller.abort()
    }, [isCatalog, language])

    useEffect(() => {
        const toggleLanguage = () => {
            setLanguage(value => value === 'en' ? 'ru' : 'en')
        }

        window.addEventListener('heroverse-language-toggle', toggleLanguage)

        return () => window.removeEventListener('heroverse-language-toggle', toggleLanguage)
    }, [])

    if (isAdminCharacters) {
        return <AdminCharacters language={language} />
    }

    if (isAdminUsers) {
        return <AdminUsers language={language} />
    }

    if (isCatalog) {
        return (
            <Catalog
                language={language}
                t={t}
                characters={characters}
                loading={catalogLoading}
                error={catalogError}
            />
        )
    }

    if (slug) {
        return (
            <CharacterPage
                key={slug}
                slug={slug}
                language={language}
                setLanguage={setLanguage}
                t={t}
            />
        )
    }

    return (
        <div className="app">
            <header className="header">
                <a className="logo" href="/">
                    HERO<span>VERSE</span>
                </a>
            </header>
            <main className="catalog-status">
                <h1>404</h1>
                <a href="/">{t.back}</a>
            </main>
        </div>
    )
}

export default App

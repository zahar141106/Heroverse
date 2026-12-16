
import { useRef, useState } from 'react'
import { RotateCcw, Menu, ArrowDown, ExternalLink, BookOpen, Cpu, Zap, Globe, Calendar, Shield } from 'lucide-react'
import CharacterViewer from './components/CharacterViewer'

const comics = [
    {
        number: '001',
        title: 'Tales of Suspense #39',
        year: '1963',
        description: 'The first appearance of Tony Stark and the birth of Iron Man.',
        tag: 'FIRST APPEARANCE'
    },
    {
        number: '002',
        title: 'Demon in a Bottle',
        year: '1979',
        description: 'One of the most personal and defining stories in Tony Stark’s life.',
        tag: 'THE HUMAN SIDE'
    },
    {
        number: '003',
        title: 'Extremis',
        year: '2005–2006',
        description: 'A new chapter in the evolution of the Iron Man armor.',
        tag: 'THE EVOLUTION'
    },
    {
        number: '004',
        title: 'Civil War II',
        year: '2016',
        description: 'A conflict that changes the future of Tony Stark.',
        tag: 'THE CONFLICT'
    }
]

function App() {
    const [resetSignal, setResetSignal] = useState(0)
    const [modelReady, setModelReady] = useState(false)
    const scrollSectionRef = useRef(null)

    return (
        <div className="app">
            <div className={`page-loader ${modelReady ? 'page-loader-hidden' : ''}`} />

            <header className="header">
                <a className="logo" href="#">
                    HERO<span>VERSE</span>
                </a>

                <div className="header-center">
                    <span className="header-indicator" />
                    CHARACTER ARCHIVE
                </div>

                <button className="menu-button" aria-label="Open menu">
                    <Menu size={21} />
                </button>
            </header>

            <section className="character-scroll-section" ref={scrollSectionRef}>
                <main className="character-stage">
                    <div className="stage-vignette" />
                    <div className="stage-grain" />

                    <div className="stage-label">
                        <span>MARVEL UNIVERSE</span>
                        <span>001 — IRON MAN</span>
                    </div>

                    <CharacterViewer
                        resetSignal={resetSignal}
                        onReady={() => setModelReady(true)}
                        scrollSectionRef={scrollSectionRef}
                    />

                    <div className="hero-heading">
                        <span className="hero-eyebrow">THE MAN BEHIND THE ARMOR</span>
                        <h1>TONY<br /><span>STARK</span></h1>
                        <p>GENIUS. BILLIONAIRE. INVENTOR. HERO.</p>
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
                            <span>DRAG TO ROTATE</span>
                            <span>SCROLL TO EXPLORE</span>
                        </div>
                    </div>

                    <div className="stage-bottom">
                        <span>ANTHONY EDWARD STARK</span>
                        <span>STARK INDUSTRIES · EST. 1940</span>
                    </div>

                    <div className="scroll-indicator">
                        <span>SCROLL TO DISCOVER</span>
                        <ArrowDown size={16} />
                    </div>
                </main>
            </section>

            <section className="story-section origin-section">
                <div className="section-index">01 / THE BEGINNING</div>

                <div className="story-grid">
                    <div className="story-copy">
                        <span className="section-kicker">A LEGEND IS BORN</span>
                        <h2>THE FIRST<br /><span>APPEARANCE</span></h2>
                        <div className="story-year">1963</div>
                        <p>
                            Before the armor. Before the Avengers. Before the legend.
                            There was a brilliant inventor whose life would change forever.
                        </p>
                        <p>
                            Tony Stark made his comic book debut in Tales of Suspense #39,
                            created by Stan Lee, Larry Lieber, Don Heck and Jack Kirby.
                        </p>
                        <div className="comic-reference">
                            <span>TALES OF SUSPENSE</span>
                            <strong>ISSUE #39</strong>
                            <span>MARCH 1963</span>
                        </div>
                    </div>

                    <div className="origin-visual">
                        <div className="origin-number">001</div>
                        <div className="origin-caption">
                            <span>THE ORIGINAL ARMOR</span>
                            <span>MARK I</span>
                        </div>
                    </div>
                </div>
            </section>

            <section className="story-section identity-section">
                <div className="section-index">02 / THE MAN</div>

                <div className="identity-heading">
                    <span className="section-kicker">BEHIND THE TECHNOLOGY</span>
                    <h2>MORE THAN<br /> <span>A MACHINE.</span></h2>
                </div>

                <p className="identity-description">
                    A mind capable of changing the world. A man constantly fighting
                    the consequences of his own inventions.
                </p>

                <div className="identity-cards">
                    <article className="identity-card">
                        <Cpu size={27} />
                        <span>01 / INTELLECT</span>
                        <h3>THE GENIUS</h3>
                        <p>Inventor, engineer and one of the most brilliant minds in the Marvel Universe.</p>
                    </article>

                    <article className="identity-card">
                        <Zap size={27} />
                        <span>02 / ENERGY</span>
                        <h3>THE ARC REACTOR</h3>
                        <p>A revolutionary energy source that became the heart of his armor and his identity.</p>
                    </article>

                    <article className="identity-card">
                        <Shield size={27} />
                        <span>03 / LEGACY</span>
                        <h3>STARK INDUSTRIES</h3>
                        <p>A technological empire transformed by Tony’s vision and responsibility.</p>
                    </article>
                </div>
            </section>

            <section className="story-section multiverse-section">
                <div className="section-index">03 / THE MULTIVERSE</div>

                <span className="section-kicker">INFINITE POSSIBILITIES</span>
                <h2>ONE NAME.<br /><span>MANY WORLDS.</span></h2>

                <div className="universe-list">
                    <article className="universe-item">
                        <span className="universe-number">616</span>
                        <div>
                            <h3>EARTH-616</h3>
                            <p>The main Marvel Comics universe. The original comic-book continuity of Tony Stark.</p>
                        </div>
                        <Globe size={23} />
                    </article>

                    <article className="universe-item">
                        <span className="universe-number">199999</span>
                        <div>
                            <h3>MARVEL CINEMATIC UNIVERSE</h3>
                            <p>The cinematic version of Tony Stark, portrayed by Robert Downey Jr.</p>
                        </div>
                        <Globe size={23} />
                    </article>

                    <article className="universe-item">
                        <span className="universe-number">1610</span>
                        <div>
                            <h3>EARTH-1610</h3>
                            <p>An alternate Ultimate Marvel universe with its own interpretation of Iron Man.</p>
                        </div>
                        <Globe size={23} />
                    </article>
                </div>
            </section>

            <section className="story-section legacy-section">
                <div className="section-index">04 / THE LEGACY</div>

                <div className="legacy-content">
                    <span className="section-kicker">SOME HEROES NEVER FADE</span>
                    <h2>I AM<br /><span>IRON MAN.</span></h2>
                    <div className="legacy-year">2019</div>
                    <p>
                        In Avengers: Endgame, Tony Stark made the ultimate sacrifice
                        to save the universe. His final act became one of the defining
                        moments of the Marvel Cinematic Universe.
                    </p>
                    <div className="legacy-note">
                        <Calendar size={18} />
                        <span>AVENGERS: ENDGAME · APRIL 2019</span>
                    </div>
                </div>
            </section>

            <section className="story-section comics-section">
                <div className="section-index">05 / THE ARCHIVE</div>

                <span className="section-kicker">EXPLORE THE ORIGINAL STORIES</span>
                <h2>THE COMIC<br /><span>COLLECTION.</span></h2>

                <div className="comics-grid">
                    {comics.map(comic => (
                        <article className="comic-card" key={comic.number}>
                            <div className="comic-cover">
                                <span>{comic.number}</span>
                                <BookOpen size={35} />
                            </div>
                            <div className="comic-info">
                                <span>{comic.tag}</span>
                                <h3>{comic.title}</h3>
                                <p>{comic.description}</p>
                                <div className="comic-footer">
                                    <span>{comic.year}</span>
                                    <ExternalLink size={16} />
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
                    EXPLORE MARVEL COMICS
                    <ExternalLink size={17} />
                </a>
            </section>

            <footer className="footer">
                <a className="logo" href="#">
                    HERO<span>VERSE</span>
                </a>
                <span>THE STORY OF TONY STARK</span>
                <span>END OF FILE — 001</span>
            </footer>
        </div>
    )
}

export default App

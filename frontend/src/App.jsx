
import { useState } from 'react'
import { RotateCcw, Menu } from 'lucide-react'
import CharacterViewer from './components/CharacterViewer'

function App() {
    const [resetSignal, setResetSignal] = useState(0)
    const [modelReady, setModelReady] = useState(false)

    return (
        <div className="app">
            <div className={`page-loader ${modelReady ? 'page-loader-hidden' : ''}`}>
                <div className="model-loader">
                    <div className="loader-spinner" />
                    <span>INITIALIZING HERO SYSTEM</span>
                </div>
            </div>

            <header className="header">
                <a className="logo" href="/">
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
                />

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
                        <span>SCROLL TO ZOOM</span>
                    </div>
                </div>

                <div className="stage-bottom">
                    <span>TONY STARK</span>
                    <span>MARK - ARMOR SYSTEM</span>
                </div>
            </main>
        </div>
    )
}

export default App

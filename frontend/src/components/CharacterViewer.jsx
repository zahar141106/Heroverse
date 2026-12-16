
import { Suspense, useEffect, useMemo, useRef } from 'react'
import { Canvas } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { EffectComposer, Bloom } from '@react-three/postprocessing'
import { gsap } from 'gsap'
import * as THREE from 'three'

function CharacterModel() {
    const { scene } = useGLTF('/models/iron-man/iron-man.glb')

    const model = useMemo(() => {
        const object = scene.clone(true)

        const box = new THREE.Box3().setFromObject(object)
        const size = box.getSize(new THREE.Vector3())
        const center = box.getCenter(new THREE.Vector3())

        const scale = 3 / size.y

        object.scale.setScalar(scale)
        object.position.set(
            -center.x * scale,
            -box.min.y * scale,
            -center.z * scale
        )

        object.updateMatrixWorld(true)

        return object
    }, [scene])

    return <primitive object={model} />
}

function Scene({ controlsRef, resetSignal }) {
    const ambientRef = useRef()
    const keyLightRef = useRef()
    const fillLightRef = useRef()
    const rimLightRef = useRef()

    useEffect(() => {
        const timeline = gsap.timeline({
            delay: 1.5
        })

        timeline.to(ambientRef.current, {
            intensity: 0.65,
            duration: 3,
            ease: 'power2.out'
        }, 0)

        timeline.to(keyLightRef.current, {
            intensity: 2.2,
            duration: 3.5,
            ease: 'power2.out'
        }, 0.3)

        timeline.to(fillLightRef.current, {
            intensity: 0.45,
            duration: 3,
            ease: 'power2.out'
        }, 0.8)

        timeline.to(rimLightRef.current, {
            intensity: 0.8,
            duration: 3,
            ease: 'power2.out'
        }, 1.2)

        return () => timeline.kill()
    }, [])

    useEffect(() => {
        if (resetSignal > 0) {
            controlsRef.current?.reset()
        }
    }, [resetSignal, controlsRef])

    return (
        <>
            <ambientLight
                ref={ambientRef}
                intensity={0.015}
            />

            <directionalLight
                ref={keyLightRef}
                position={[2, 4, 5]}
                intensity={0}
                color="#ffffff"
            />

            <directionalLight
                ref={fillLightRef}
                position={[-4, 2, 3]}
                intensity={0}
                color="#c5d8f5"
            />

            <directionalLight
                ref={rimLightRef}
                position={[0, 2.55, 2.8]}
                intensity={0}
                color="#8baeff"
            />

            <Suspense fallback={null}>
                <CharacterModel />
            </Suspense>

            <OrbitControls
                ref={controlsRef}
                makeDefault
                target={[0, 2.55, 0]}
                enableDamping
                dampingFactor={0.08}
                enablePan={false}
                minDistance={1.8}
                maxDistance={7}
                minPolarAngle={0.65}
                maxPolarAngle={2.2}
                rotateSpeed={0.6}
                zoomSpeed={0.7}
            />

            <EffectComposer multisampling={0}>
                <Bloom
                    intensity={0.45}
                    luminanceThreshold={1.2}
                    luminanceSmoothing={0.2}
                />
            </EffectComposer>
        </>
    )
}

function CharacterViewer({ resetSignal }) {
    const controlsRef = useRef()

    return (
        <div className="character-viewer">
            <Canvas
                camera={{
                    position: [0, 2.15, 2.8],
                    fov: 24,
                    near: 0.1,
                    far: 100
                }}
                dpr={[1, 1.2]}
                gl={{
                    antialias: false,
                    alpha: true,
                    powerPreference: 'high-performance'
                }}
                onCreated={({ gl }) => {
                    gl.outputColorSpace = THREE.SRGBColorSpace
                    gl.toneMapping = THREE.ACESFilmicToneMapping
                    gl.toneMappingExposure = 1
                }}
            >
                <Scene
                    controlsRef={controlsRef}
                    resetSignal={resetSignal}
                />
            </Canvas>
        </div>
    )
}

useGLTF.preload('/models/iron-man/iron-man.glb')

export default CharacterViewer

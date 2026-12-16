
import { Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { EffectComposer, Bloom } from '@react-three/postprocessing'
import { gsap } from 'gsap'
import * as THREE from 'three'

function CharacterModel({ onReady }) {
    const { scene } = useGLTF('/models/iron-man/iron-man.glb')
    const { gl, scene: worldScene, camera } = useThree()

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

    useEffect(() => {
        let cancelled = false

        gl.compileAsync(worldScene, camera)
            .catch(() => {})
            .finally(() => {
                if (!cancelled) onReady()
            })

        return () => {
            cancelled = true
        }
    }, [gl, worldScene, camera, model, onReady])

    return <primitive object={model} />
}

function Scene({ controlsRef, resetSignal, modelReady, onModelReady }) {
    const ambientRef = useRef()
    const keyLightRef = useRef()
    const fillLightRef = useRef()
    const rimLightRef = useRef()

    useEffect(() => {
        if (!modelReady) return

        const timeline = gsap.timeline()

        timeline.to(ambientRef.current, {
            intensity: 0.65,
            duration: 2.5,
            ease: 'power2.out'
        }, 1)

        timeline.to(keyLightRef.current, {
            intensity: 2.2,
            duration: 3,
            ease: 'power2.out'
        }, 1.2)

        timeline.to(fillLightRef.current, {
            intensity: 0.45,
            duration: 2.5,
            ease: 'power2.out'
        }, 1.6)

        timeline.to(rimLightRef.current, {
            intensity: 0.8,
            duration: 2.5,
            ease: 'power2.out'
        }, 1.9)

        return () => timeline.kill()
    }, [modelReady])

    useEffect(() => {
        if (resetSignal > 0) {
            controlsRef.current?.reset()
        }
    }, [resetSignal, controlsRef])

    return (
        <>
            <ambientLight ref={ambientRef} intensity={0.015} />
            <directionalLight
                ref={keyLightRef}
                position={[2, 4, 5]}
                intensity={0}
                color="#fff"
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
                <CharacterModel onReady={onModelReady} />
            </Suspense>

            <OrbitControls
                ref={controlsRef}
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

function CharacterViewer({ resetSignal, onReady }) {
    const controlsRef = useRef()
    const onReadyRef = useRef(onReady)
    const [modelReady, setModelReady] = useState(false)

    useEffect(() => {
        onReadyRef.current = onReady
    }, [onReady])

    const handleModelReady = useCallback(() => {
        setModelReady(true)
        onReadyRef.current?.()
    }, [])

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
                    powerPreference: 'high-performance',
                    outputColorSpace: THREE.SRGBColorSpace,
                    toneMapping: THREE.ACESFilmicToneMapping,
                    toneMappingExposure: 1
                }}
            >
                <Scene
                    controlsRef={controlsRef}
                    resetSignal={resetSignal}
                    modelReady={modelReady}
                    onModelReady={handleModelReady}
                />
            </Canvas>
        </div>
    )
}

useGLTF.preload('/models/iron-man/iron-man.glb')

export default CharacterViewer

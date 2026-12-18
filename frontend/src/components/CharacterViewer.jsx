
import { Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, useGLTF } from '@react-three/drei'
import { EffectComposer, Bloom } from '@react-three/postprocessing'
import { gsap } from 'gsap'
import * as THREE from 'three'

function CharacterModel({ modelPath, onReady, modelRef }) {
    const { scene } = useGLTF(modelPath)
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
            .catch(() => { })
            .finally(() => {
                if (!cancelled) onReady()
            })

        return () => {
            cancelled = true
        }
    }, [gl, worldScene, camera, model, onReady])

    return <primitive ref={modelRef} object={model} />
}

function Scene({
    controlsRef,
    resetSignal,
    modelReady,
    onModelReady,
    scrollSectionRef,
    modelPath
}) {
    const ambientRef = useRef()
    const keyLightRef = useRef()
    const fillLightRef = useRef()
    const rimLightRef = useRef()
    const modelRef = useRef()
    const raycaster = useMemo(() => new THREE.Raycaster(), [])

    const { gl, camera } = useThree()

    const isSpiderMan = modelPath.includes('spider-man')
    const initialTargetY = isSpiderMan ? 1.5 : 2.55
    const initialCameraPosition = useMemo(
        () => new THREE.Vector3(
            0,
            2.15,
            isSpiderMan ? 10 : 2.8
        ),
        [isSpiderMan]
    )

    const resetCamera = useCallback(() => {
        const controls = controlsRef.current

        if (!controls) return

        camera.position.copy(initialCameraPosition)
        controls.target.set(0, initialTargetY, 0)
        controls.update()
        controls.saveState()
    }, [camera, controlsRef, initialCameraPosition, initialTargetY])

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
        const canvas = gl.domElement

        const handleWheel = event => {
            if (!modelRef.current || !controlsRef.current) return

            const rect = canvas.getBoundingClientRect()

            if (
                event.clientX < rect.left ||
                event.clientX > rect.right ||
                event.clientY < rect.top ||
                event.clientY > rect.bottom
            ) {
                return
            }

            const pointer = new THREE.Vector2(
                ((event.clientX - rect.left) / rect.width) * 2 - 1,
                -((event.clientY - rect.top) / rect.height) * 2 + 1
            )

            raycaster.setFromCamera(pointer, camera)

            const intersections = raycaster.intersectObject(modelRef.current, true)

            if (!intersections.length) return

            event.preventDefault()

            const controls = controlsRef.current
            const direction = camera.position.clone().sub(controls.target)
            const distance = direction.length()

            const nextDistance = THREE.MathUtils.clamp(
                distance * (event.deltaY > 0 ? 1.08 : 0.92),
                1.8,
                7
            )

            camera.position.copy(
                controls.target.clone().add(
                    direction.normalize().multiplyScalar(nextDistance)
                )
            )

            controls.update()
        }

        window.addEventListener('wheel', handleWheel, {
            passive: false,
            capture: true
        })

        return () => {
            window.removeEventListener('wheel', handleWheel, true)
        }
    }, [gl, camera, raycaster, controlsRef])

    useEffect(() => {
        if (resetSignal > 0) {
            resetCamera()
        }
    }, [resetSignal, resetCamera])

    useFrame((_, delta) => {
        if (isSpiderMan) return

        const section = scrollSectionRef.current
        const controls = controlsRef.current

        if (!section || !controls) return

        const sectionTop = section.getBoundingClientRect().top + window.scrollY
        const scrollRange = Math.max(
            section.offsetHeight - window.innerHeight,
            1
        )

        const progress = THREE.MathUtils.clamp(
            (window.scrollY - sectionTop) / scrollRange,
            0,
            1
        )

        const targetY = THREE.MathUtils.lerp(2.55, 0.85, progress)
        const nextTargetY = THREE.MathUtils.damp(
            controls.target.y,
            targetY,
            5,
            delta
        )

        const difference = nextTargetY - controls.target.y

        controls.target.y = nextTargetY
        camera.position.y += difference
    })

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
                <CharacterModel
                    key={modelPath}
                    modelPath={modelPath}
                    modelRef={modelRef}
                    onReady={onModelReady}
                />
            </Suspense>

            <OrbitControls
                ref={controlsRef}
                target={[0, initialTargetY, 0]}
                enableDamping
                dampingFactor={0.08}
                enablePan={false}
                enableZoom={false}
                minDistance={1.8}
                maxDistance={7}
                minPolarAngle={0.65}
                maxPolarAngle={2.2}
                rotateSpeed={0.6}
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

function CharacterViewer({
    modelPath = '/models/iron-man/iron-man.glb',
    resetSignal,
    onReady,
    scrollSectionRef
}) {
    const controlsRef = useRef()
    const onReadyRef = useRef(onReady)
    const [modelReady, setModelReady] = useState(false)

    const isSpiderMan = modelPath.includes('spider-man')

    const resolvedModelPath = useMemo(() => {
        if (!isSpiderMan) return modelPath

        const separator = modelPath.includes('?') ? '&' : '?'
        return `${modelPath}${separator}v=3`
    }, [modelPath, isSpiderMan])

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
                    position: isSpiderMan ? [0, 2.15, 10] : [0, 2.15, 2.8],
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
                    scrollSectionRef={scrollSectionRef}
                    modelPath={resolvedModelPath}
                />
            </Canvas>
        </div>
    )
}

useGLTF.preload('/models/iron-man/iron-man.glb')
useGLTF.preload('/models/spider-man/spider-man.glb?v=3')

export default CharacterViewer

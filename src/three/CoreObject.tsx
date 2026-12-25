import { useMemo, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, Float, Lightformer } from '@react-three/drei'
import * as THREE from 'three'

/*
 * A chrome "processor core": faceted metal icosahedron inside an ember
 * wireframe shell, orbited by a ring of points. It leans toward the cursor.
 * Lighting comes from in-scene Lightformers, so no HDR file is downloaded.
 */

type Props = { active: boolean; lite: boolean; reduced: boolean }

function Core({ reduced }: { reduced: boolean }) {
  const group = useRef<THREE.Group>(null)
  const shell = useRef<THREE.LineSegments>(null)
  const ring = useRef<THREE.Points>(null)

  const shellGeo = useMemo(() => new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1.55, 1)), [])
  const ringGeo = useMemo(() => {
    const n = 260
    const p = new Float32Array(n * 3)
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2
      const r = 2.25 + (Math.random() - 0.5) * 0.25
      p[i * 3] = Math.cos(a) * r
      p[i * 3 + 1] = (Math.random() - 0.5) * 0.08
      p[i * 3 + 2] = Math.sin(a) * r
    }
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.BufferAttribute(p, 3))
    return g
  }, [])

  useFrame((state, delta) => {
    const g = group.current
    if (!g) return
    const speed = reduced ? 0 : 1
    g.rotation.y += delta * 0.18 * speed
    // lean toward the pointer
    const tx = state.pointer.y * -0.35
    const tz = state.pointer.x * -0.25
    g.rotation.x += (tx - g.rotation.x) * 0.06
    g.rotation.z += (tz - g.rotation.z) * 0.06
    if (shell.current) shell.current.rotation.y -= delta * 0.32 * speed
    if (ring.current) ring.current.rotation.y += delta * 0.4 * speed
  })

  return (
    <group ref={group}>
      <Float speed={reduced ? 0 : 1.4} rotationIntensity={0.4} floatIntensity={0.6}>
        <mesh>
          <icosahedronGeometry args={[1, 0]} />
          <meshStandardMaterial color="#e6e6ec" metalness={0.92} roughness={0.2} flatShading envMapIntensity={2.2} />
        </mesh>
        <lineSegments ref={shell} geometry={shellGeo}>
          <lineBasicMaterial color="#ff4a24" transparent opacity={0.55} />
        </lineSegments>
      </Float>
      <points ref={ring} geometry={ringGeo} rotation={[0.35, 0, 0.12]}>
        <pointsMaterial size={0.03} color="#ffffff" transparent opacity={0.6} depthWrite={false} />
      </points>
    </group>
  )
}

export default function CoreObject({ active, lite, reduced }: Props) {
  return (
    <Canvas
      dpr={lite ? 1 : [1, 1.5]}
      camera={{ position: [0, 0, 6.2], fov: 38 }}
      gl={{ antialias: !lite, alpha: true }}
      frameloop={active ? 'always' : 'never'}
    >
      <ambientLight intensity={0.35} />
      <directionalLight position={[3, 4, 5]} intensity={2.2} />
      <pointLight position={[-4, -2, 3]} intensity={18} color="#ff5a2a" />
      <Core reduced={reduced} />
      <Environment resolution={lite ? 64 : 128} frames={1}>
        <Lightformer form="rect" intensity={4} position={[0, 4, -2]} scale={[10, 2, 1]} />
        <Lightformer form="rect" intensity={2.4} position={[-5, 0, 1]} rotation-y={Math.PI / 2} scale={[6, 3, 1]} />
        <Lightformer form="rect" intensity={3} color="#ff5a2a" position={[5, -1, 1]} rotation-y={-Math.PI / 2} scale={[5, 2, 1]} />
        <Lightformer form="ring" intensity={1.5} position={[0, -3, 3]} scale={3} />
      </Environment>
    </Canvas>
  )
}

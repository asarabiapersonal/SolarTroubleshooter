// The parts of three.js r187 the 3D viewer uses. Bundled by tools/build_three.py into web/src/vendor/three3d.js
// (an IIFE that defines `T3`); build_web.py inlines it inside a function so it is only run when a 3D view opens.
export {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, BoxGeometry, CylinderGeometry, PlaneGeometry, CircleGeometry,
  MeshStandardMaterial, MeshBasicMaterial, ShadowMaterial, LineBasicMaterial, LineDashedMaterial, EdgesGeometry, LineSegments,
  BufferGeometry, Float32BufferAttribute, HemisphereLight, DirectionalLight, AmbientLight, Raycaster, Vector2, Vector3,
  Box3, Sphere, Color, MathUtils, SRGBColorSpace, NeutralToneMapping, PCFShadowMap, DoubleSide, Shape, ExtrudeGeometry,
} from "three";
export { OrbitControls } from "three/addons/controls/OrbitControls.js";
export { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

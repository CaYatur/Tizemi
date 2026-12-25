const S = Math.sin, A = (o) => () => ({ hip: [0, 0, 0], ...o });
export const POZ = {
  // chibi duruşları: baş büyük olduğu için kollar yana açık tutulur
  c_dur: A({ hips: [0, 4, 0], chest: [-3, -3, 0], head: [2, 3, -5], upperArmL: [2, 0, -10], upperArmR: [2, 0, 10], lowerArmL: [-14, 0, 6], lowerArmR: [-14, 0, -6], footLAt: [0.035, 0, 0.01, 4], footRAt: [-0.035, 0, 0, -12], fist: { L: .35, R: .35 } }),
  c_selam: A({ hips: [0, 4, -4], spine: [0, 0, 5], chest: [-4, 0, 3], head: [0, 4, -9], upperArmL: [-14, 0, 62], lowerArmL: [-8, 0, 40], handL: [0, 0, -6], upperArmR: [6, 0, 6], lowerArmR: [-20, 0, -8], footLAt: [0.045, 0, 0.01, 6], footRAt: [-0.035, 0, 0, -12], fist: { L: .02, R: .35 } }),
  c_cosku: A({ hip: [0, 0.16, 0], hips: [0, 0, 3], chest: [-8, 0, 0], head: [-6, 0, 5], upperArmL: [-12, 0, 68], lowerArmL: [-6, 0, 24], upperArmR: [-12, 0, -68], lowerArmR: [-6, 0, -24], footLAt: [0.09, 0.20, -0.10, 6, 22], footRAt: [-0.05, 0.12, 0, -14, 20], fist: { L: .95, R: .95 } }),
  c_kos: A({ hip: [0, 0.03, 0.02], hips: [8, -14, 0], spine: [6, 8, 0], chest: [4, 12, 0], neck: [-6, 0, 0], head: [-10, 4, 0], upperArmL: [46, 0, -14], lowerArmL: [-84, 0, 0], upperArmR: [-52, 0, 14], lowerArmR: [-84, 0, 0], footLAt: [0, 0.07, 0.36, 4, -14], footRAt: [0, 0.30, -0.40, -4, 62], fist: { L: .95, R: .95 } }),
};
// chibi ölçüleri: kemik adı -> [kalınlık, boy]
export const OLCU = { head: [2.3, 2.25], kuyruk: [1.9, 1.42], yan: [2.2, 1.75], neck: [.80, .45], chest: [.98, .78], spine: [.96, .72], hips: [.98, .80], shoulder: [.92, .92], upperArm: [1.18, .74], lowerArm: [1.16, .70], hand: [1.25, 1.12], upperLeg: [.98, .68], lowerLeg: [.90, .50], foot: [1.16, 1.12], toes: [1.24, 1.16], etek: [.98, .66], mont: [.98, .76] };

;; Wick's brain, the slow part made fast (Rules Engine v3.75). out[r] = sc[r] * xs * sum_i q[r,i] * xq[i]
;; q: int8 weight rows (one scale per row, sc). xq: the input vector as int16 (scaled so its largest value is 32767; xs undoes it).
;; Each step multiplies 16 weights with i32x4.dot_i16x8_s (8 multiply-adds per instruction); every 256 columns the integer sum
;; moves into a float total so it can never overflow. cols must be a multiple of 16 (every SmolLM2 matrix is).
(module
  (import "env" "mem" (memory 1 65536))
  (func (export "matvec") (param $q i32) (param $sc i32) (param $rows i32) (param $cols i32) (param $x i32) (param $xs f32) (param $out i32)
    (local $r i32) (local $p i32) (local $end i32) (local $blk i32) (local $xp i32) (local $acc v128) (local $f v128) (local $w v128)
    (local.set $p (local.get $q))
    (block $done (loop $rowl
      (br_if $done (i32.ge_u (local.get $r) (local.get $rows)))
      (local.set $f (f32x4.splat (f32.const 0))) (local.set $end (i32.add (local.get $p) (local.get $cols))) (local.set $xp (local.get $x))
      (block $rd (loop $bl
        (br_if $rd (i32.ge_u (local.get $p) (local.get $end)))
        (local.set $acc (i32x4.splat (i32.const 0)))
        (local.set $blk (i32.add (local.get $p) (i32.const 256))) (if (i32.gt_u (local.get $blk) (local.get $end)) (then (local.set $blk (local.get $end))))
        (block $id (loop $il
          (br_if $id (i32.ge_u (local.get $p) (local.get $blk)))
          (local.set $w (v128.load (local.get $p)))
          (local.set $acc (i32x4.add (local.get $acc) (i32x4.dot_i16x8_s (i16x8.extend_low_i8x16_s (local.get $w)) (v128.load (local.get $xp)))))
          (local.set $acc (i32x4.add (local.get $acc) (i32x4.dot_i16x8_s (i16x8.extend_high_i8x16_s (local.get $w)) (v128.load offset=16 (local.get $xp)))))
          (local.set $p (i32.add (local.get $p) (i32.const 16))) (local.set $xp (i32.add (local.get $xp) (i32.const 32)))
          (br $il)))
        (local.set $f (f32x4.add (local.get $f) (f32x4.convert_i32x4_s (local.get $acc))))
        (br $bl)))
      (f32.store (i32.add (local.get $out) (i32.shl (local.get $r) (i32.const 2)))
        (f32.mul (f32.mul (f32.load (i32.add (local.get $sc) (i32.shl (local.get $r) (i32.const 2)))) (local.get $xs))
          (f32.add (f32.add (f32x4.extract_lane 0 (local.get $f)) (f32x4.extract_lane 1 (local.get $f))) (f32.add (f32x4.extract_lane 2 (local.get $f)) (f32x4.extract_lane 3 (local.get $f))))))
      (local.set $r (i32.add (local.get $r) (i32.const 1)))
      (br $rowl)))))

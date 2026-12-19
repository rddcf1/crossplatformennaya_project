; xorshift32 is implemented HERE in Lisp, not via Python random.
; Python integers are unbounded, so explicitly mask the state to 32 bits.
(define state 1)
(define rnd
  (lambda ()
    (if (= state 0) (set! state 2463534242) #f)
    (set! state (bit-and (bit-xor state (shl state 13)) 4294967295))
    (set! state (bit-and (bit-xor state (shr state 17)) 4294967295))
    (set! state (bit-and (bit-xor state (shl state 5)) 4294967295))
    state))
(canvas 640 400 "#071025")
(for i 1 220
  (define x (mod (rnd) 640))
  (define y (mod (rnd) 400))
  (define radius (+ 1 (mod (rnd) 3)))
  (star x y radius (if (= (mod i 3) 0) "#ffd88a" "#ffffff")))

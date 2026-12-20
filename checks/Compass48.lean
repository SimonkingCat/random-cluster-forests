import Mathlib

/- Scalar parts of (32), (33), (35), (39)--(43).
   The graph sums, contraction, matrix enumeration and induction are separate. -/
namespace Compass48
noncomputable section

theorem original (p s a j k : ℝ) :
    (1-p-s+a-(j+k))*a-((p-a+j+k)*(s-a+j+k)-(j-k)^2)
         = a-p*s-(p+s-a)*(j+k)-4*j*k := by ring

theorem payment {a b c : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (h : c^2 ≤ a*b) :
    2*c ≤ a+b := by nlinarith [sq_nonneg (a-b)]

/-- Bilinear expansion, two independent formal slots. -/
theorem parallelForm (a b h i p q r s : ℝ) :
    (1+r+s)*(a*b+(h+r*a+r*p)*b+a*(i+s*b+s*q)+(h+r*a+r*p)*q+p*(i+s*b+s*q))
        -((1+r+s)*a+h+(r+s)*p)*((1+r+s)*b+i+(r+s)*q)
       = (1+r+s)*(p*q)-(p-h)*(q-i) := by ring

theorem bundleForm (a b h p q r s : ℝ) :
    (1+r+s)*p*q-(p-h)*q+r*s*a*q+b
       = (r*p+h+s*(p+r*a))*q+b := by ring

theorem pathOrder {x m : ℝ} (hm : 0 ≤ m) (h : m ≤ x) :
    |2*m-x| ≤ x := by rw [abs_le]; constructor <;> linarith

theorem offdiag {r x y u v w : ℝ}
    (hx : |x| ≤ u) (hy : |2*y+r*w| ≤ r*v) :
    2*x*y ≤ r*(u*v-x*w) := by
  have b := mul_le_mul hx hy (abs_nonneg _) ((abs_nonneg _).trans hx)
  rw [← abs_mul] at b
  linear_combination (le_abs_self _).trans b

theorem diag {a b c d : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : a ≤ c) (hd : b ≤ d) :
    a*b ≤ c*d - (c-a)*(d-b) := by
  linear_combination mul_le_mul_of_nonneg_left hd ha + mul_le_mul_of_nonneg_right hc hb

theorem prodSum {x y a b c d : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hc : 0 ≤ c) (hd : 0 ≤ d) (hx : x^2 ≤ a*b) (hy : y^2 ≤ c*d) :
    -2*x*y ≤ a*d+b*c := by
  have h1 : (-(x*y))^2 ≤ a*d*(b*c) := by
    rw [neg_sq,mul_pow,show a*d*(b*c)=a*b*(c*d) by ring]
    exact mul_le_mul hx hy (sq_nonneg _) (mul_nonneg ha hb)
  linear_combination payment (mul_nonneg ha hd) (mul_nonneg hb hc) h1

theorem mixed {a b c d h i j k r s u v x y w z : ℝ}
    (hr : 0 ≤ r) (hs : 0 ≤ s)
    (hh : 0 ≤ h) (hi : 0 ≤ i) (hj : 0 ≤ j) (hk : 0 ≤ k)
    (ha : h ≤ a) (hb : i ≤ b) (hc : j ≤ c) (hd : k ≤ d)
    (hy : y^2 ≤ h*i) (hz : z^2 ≤ j*k)
    (hx : |x| ≤ u) (hw : |w| ≤ v) (huv : 2*u*v ≤ a*d+b*c)
    (hy' : |2*y+r*x| ≤ r*u) (hz' : |2*z+s*w| ≤ s*v) :
    2*((a-h)*(d-k)+(b-i)*(c-j)-2*(x-y)*(w-z)) ≤
      (2+r+s)*(a*d+b*c-2*x*w) := by
  linear_combination 2*diag hh hk ha hd + 2*diag hi hj hb hc +
    2*prodSum hh hi hj hk hy hz + 2*offdiag hw hy' +
    2*offdiag hx hz' + (r+s)*huv

theorem margin {r p q : ℝ} (hr : 0 ≤ r) (hp : 0 ≤ p)
    (h : 2*q ≤ (2+r)*p) :
    0 ≤ (1+r)*p-q ∧ r*p ≤ 2*((1+r)*p-q) := by
  constructor <;> nlinarith [mul_nonneg hr hp]

theorem addLink (r t p u a b : ℝ) :
    (1+r+t)*(p+a)-(u+(a-b))-((1+r)*p-u) = t*p+(r+t)*a+b := by ring

#print axioms original
#print axioms payment
#print axioms parallelForm
#print axioms bundleForm
#print axioms pathOrder
#print axioms offdiag
#print axioms diag
#print axioms prodSum
#print axioms mixed
#print axioms margin
#print axioms addLink
end
end Compass48

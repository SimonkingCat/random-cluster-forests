import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.LinearCombination
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
namespace RC171
noncomputable section
set_option maxHeartbeats 1800000

theorem sameRoot (x y h e : ℝ)
    (ha : x-h ≤ x*e) (hb : e ≤ 1-y) (hx : 0 ≤ x) :
    0 ≤ h-x*y := by
  linarith [mul_le_mul_of_nonneg_left hb hx]

theorem wiredProduct (z w a y b h : ℝ) :
    w*(z*h-a*y) = z*(w*h-a*b)+a*(z*b-w*y) := by ring

theorem wiredSign (z w a y b h : ℝ) (hz : 0 ≤ z) (hw : 0 < w)
    (ha : 0 ≤ a) (hc : 0 ≤ w*h-a*b) (hm : 0 ≤ z*b-w*y) :
    0 ≤ z*h-a*y := by
  have h1 : 0 ≤ w*(z*h-a*y) := by
    rw [wiredProduct]
    exact add_nonneg (mul_nonneg hz hc) (mul_nonneg ha hm)
  exact nonneg_of_mul_nonneg_right h1 hw

theorem bothWays (x y a b j h : ℝ) :
    j+h-x*b-y*a = (j-x*y)+(h-a*b)+(a-x)*(b-y) := by ring

theorem mixedSign (x y a b j h : ℝ) (hf : 0 ≤ j-x*y)
    (he : 0 ≤ h-a*b) (hx : x ≤ a) (hy : y ≤ b) :
    0 ≤ j+h-x*b-y*a := by
  rw [bothWays]
  exact add_nonneg (add_nonneg hf he) (mul_nonneg (sub_nonneg.mpr hx) (sub_nonneg.mpr hy))

theorem pairSign (l f b d : ℝ) (he : l = 4*(3*f+b+d))
    (hf : 0 ≤ f) (hb : 0 ≤ b) (hd : 0 ≤ d) : 0 ≤ l := by linarith

theorem changeParameter (q : ℝ) (hq : 0 < q) (hl : q < 1) :
    0 < q/(1-q) ∧ q = (q/(1-q))/(1+q/(1-q)) := by
  have hv : 0 < 1-q := by linarith
  have ht : 0 < q/(1-q) := div_pos hq hv
  refine ⟨ht, ?_⟩
  apply (eq_div_iff (show 1+q/(1-q) ≠ 0 by positivity)).2
  field_simp
  ring

theorem transform (q t a b c d : ℝ) (hp : q*(1+t) = t) :
    (1+t)^3*(a+b*q+c*q^2+d*q^3) =
      a+(3*a+b)*t+(3*a+2*b+c)*t^2+(a+b+c+d)*t^3 := by
  linear_combination (b*(1+t)^2+c*(1+t)*(q*(1+t)+t)+
    d*((q*(1+t))^2+q*(1+t)*t+t^2))*hp

theorem nonnegSeries (a b c d t : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hc : 0 ≤ c) (hd : 0 ≤ d) (ht : 0 ≤ t) :
    0 ≤ a+b*t+c*t^2+d*t^3 := by positivity

theorem negativeJoin :
    (58668015628:ℤ)*23582163626-38087366702*36358582988 =
    -1283938876833718448 := by norm_num

theorem exteriorViolation :
    (38087366702:ℤ)*(5340158848+2873123208)-58668015628*5340158848 =
    -474237256637977232 := by norm_num

theorem prefixStep (u v a b c : ℝ) (hu : 0 ≤ u) (hv : 0 ≤ v)
    (hc : c ≤ b) (ha : 0 ≤ c) (hs : 0 ≤ u+a) :
    0 ≤ v + (b-c)*u + c*(u+a) := by
  exact add_nonneg (add_nonneg hv (mul_nonneg (sub_nonneg.mpr hc) hu)) (mul_nonneg ha hs)

theorem partialSum (prev acc x a b : ℝ) :
    (acc-b*prev)+(b-a)*prev+a*(prev+x)=acc+a*x := by ring

theorem recurrence (p : ℕ → ℝ) (b : ℝ)
    (h0 : 0 < p 0) (hd : ∀ n, 0 ≤ p (n+1)-b*p n) (hp : 0 < b) :
    ∀ n, 0 < p n := by
  intro n
  induction n with
  | zero => exact h0
  | succ n ih => exact lt_of_lt_of_le (mul_pos hp ih) (sub_nonneg.mp (hd n))

theorem twoDifferences (x y z a b c : ℝ) :
    (x*a^2 + y*b^2 + z*c^2 - b*(x*a+y*b+z*c)) -
      c*((x*a+y*b+z*c)-b*(x+y+z)) = x*(a-b)*(a-c) := by ring

theorem markerViolation :
    (1967942:ℤ)*347771-4864396*148051 = -35785534914 := by norm_num

theorem smallTable :
    (497:ℤ)*211-330*330 = -4033 ∧ (211:ℤ)*48-119*119 = -4033 := by norm_num

end
end RC171

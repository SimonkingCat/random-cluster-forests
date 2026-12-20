import Mathlib

namespace ThreePoint

-- Coefficients x,y,z are p_ab, p_ac, p_bc, and t is p_abc.
theorem starRayleigh (x y z t s : ℝ) :
    (1 + (1-x)*s)*(1 + (1-y)*s) -
      (1+s)*(1-z+(1-x-y-z+2*t)*s) =
    z*(1+s)^2-2*t*s*(1+s)+x*y*s^2 := by ring

theorem homogenized (x y z t a b : ℝ) (hab : b ≠ a) :
    (b-a)^2*(z*(1 + a/(b-a))^2-2*t*(a/(b-a))*(1+a/(b-a))+
            x*y*(a/(b-a))^2) = z*b^2-2*t*a*b+x*y*a^2 := by
  have h : b-a ≠ 0 := sub_ne_zero.mpr hab
  field_simp
  ring

theorem sharp (x y z t : ℝ) (hz : 0 < z)
    (h : ∀ a b : ℝ, 0 ≤ z*b^2-2*t*a*b+x*y*a^2) :
    t^2 ≤ x*y*z := by
  have hv := h z t
  have hw : 0 ≤ z * (x*y*z - t^2) := by linarith
  exact sub_nonneg.mp (nonneg_of_mul_nonneg_right hw hz)

theorem slack (x y z t : ℝ) :
    (x+t)*(y+t)*(z+t)-t^2*(1+x+y+z+t) =
      x*y*z+(x*y+x*z+y*z)*t-t^2 := by ring

theorem discriminant (x y z t : ℝ) :
    let d := x*y + y*z + z*x - t
    (x*(1+x)+d)*(y*(1+y)+d)*(z*(1+z)+d) -
      (x*y*z-d*(1+x+y+z))^2 =
    (1+x+y+z+t)*(x*y*z+(x*y+x*z+y*z)*t-t^2) := by
  dsimp only
  ring

-- Removing part of a matching operator at edge b-j leaves this difference.
theorem variation (Z B C BC BJ BCJ v : ℝ) :
    B*(C+v*BCJ)-(Z+v*BJ)*BC =
    B*C-Z*BC - v*(BJ*BC-B*BCJ) := by ring

-- The unrestricted identity also tests the sign multiplying the first difference.
theorem productRule (Z B C BC J BJ CJ BCJ : ℝ) :
    B^2*(J*C-Z*CJ) = (B*J+Z*BJ)*(B*C-Z*BC)
      - B*Z*(BJ*C+B*CJ-J*BC-Z*BCJ) + Z^2*(BJ*BC-B*BCJ) := by
  ring

-- Consequence at a real zero of the Rayleigh difference.
theorem propagate (Z B C BC J BJ CJ BCJ : ℝ)
    (hb : B ≠ 0)
    (h0 : B*C-Z*BC = 0)
    (hs : BJ*C+B*CJ-J*BC-Z*BCJ = 0)
    (hop : BJ*BC-B*BCJ = 0) :
    J*C-Z*CJ = 0 := by
  have h : B^2*(J*C-Z*CJ) = 0 := by
    rw [productRule Z B C BC J BJ CJ BCJ, h0, hs, hop]
    ring
  exact (mul_eq_zero.mp h).resolve_left (pow_ne_zero 2 hb)

theorem zeroCase (a u v t : ℝ)
    (h : u*a^2-2*t*a+v = 0) (htri : t^2 ≤ u*v) :
    t=a*u ∧ v=a*t := by
  have he : (t-a*u)^2 ≤ 0 := by
    nlinarith [congrArg (fun w : ℝ => u*w) h]
  have h1 : t - a*u = 0 := by nlinarith
  have h2 : t = a*u := sub_eq_zero.mp h1
  exact ⟨h2, by rw [h2] at h ⊢; linarith⟩

-- The positive-q boundary case in the paper.
theorem triangle (q : ℝ) :
    16*(q^2+3*q+4) - (q+4)^3 = q^2*(4-q) := by ring

-- Algebra of the forced-merge covariance decomposition.
theorem merged (p y j joint : ℝ) :
    joint - p*y = p*j + (joint-p*(y+j)) := by ring

#print axioms starRayleigh
#print axioms homogenized
#print axioms sharp
#print axioms slack
#print axioms discriminant
#print axioms variation
#print axioms productRule
#print axioms propagate
#print axioms zeroCase
#print axioms triangle
#print axioms merged
end ThreePoint

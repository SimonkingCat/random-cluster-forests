import Mathlib

/- Scalar inequalities for the signed crossing estimates.  Graph enumeration,
   product decompositions and payments of individual supports are separate. -/
namespace Cycles48
noncomputable section

theorem envelope {q j l a b o u e p r : ℝ} (hq : 0 ≤ q) (hq' : q ≤ 1)
    (he : 0 ≤ e) (hp : 0 ≤ p) (hm : e ≤ j-o-a) (hn : p ≤ l-u-b)
    (hr : o*u+o*b+a*u ≤ r) :
    (q*j+(1-q)*(o+a))*(q*l+(1-q)*(u+b)) ≤
       q*(j*l-(1-q)*e*p)+(1-q)*(r+a*b) := by
  have hk : 0 ≤ 1-q := by linarith
  have hx : e*p ≤ (j-o-a)*(l-u-b) := mul_le_mul hm hn hp (he.trans hm)
  linear_combination q*(1-q)*hx + (1-q)*hr

theorem upper {k a b t s w v r X Y : ℝ} (hk : 0 ≤ k) (hk' : k ≤ 1)
    (ht : t ≤ a) (hs : s ≤ b) (hw : a ≤ w) (hv : b ≤ v) (hr : w*v ≤ r)
    (hx : |X| ≤ w-k*(a-t)) (hy : |Y| ≤ v-k*(b-s)) :
    |X*Y| ≤ r-k*(a*b-t*s) := by
  rw [abs_mul]
  apply le_trans (mul_le_mul hx hy (abs_nonneg _) ((abs_nonneg _).trans hx))
  have ha := sub_nonneg.mpr ht
  have hb := sub_nonneg.mpr hs
  linear_combination hr + k*(a-t)*hv + k*(b-s)*hw + k*(a-t)*(b-s)*hk'

theorem both {k a t w X : ℝ} (hk' : k ≤ 1)
    (ht : 0 ≤ t) (ha : t ≤ a)
    (h1 : a+t-w ≤ X) (h2 : X ≤ w-k*(a-t)) :
    |X| ≤ w-k*(a-t) := by
  have hd := sub_nonneg.mpr ha
  rw [abs_le]
  exact ⟨by linear_combination h1 + (a-t)*hk' + 2*ht,h2⟩

theorem cross {k a b t s w v : ℝ} (hk : 0 ≤ k) (hk' : k ≤ 1)
    (ht : 0 ≤ t) (ha : t ≤ a) (hs : s ≤ b) (hw : a ≤ w) (hv : b ≤ v) :
    a*b+t*s-w*v ≤ (a+t-w)*(v-k*(b-s)) := by
  have aa := ht.trans ha
  have hb := sub_nonneg.mpr hs
  linear_combination (a+t)*hv + k*(b-s)*hw + (b-s)*t*hk'

theorem lowlow {a b t s w v : ℝ}
    (ht : t ≤ a) (hs : s ≤ b) (hw : a ≤ w) (hv : b ≤ v) :
    a*b+t*s-w*v ≤ (a+t-w)*(b+s-v) := by
  have h1 := sub_nonneg.mpr (ht.trans hw)
  have h2 := sub_nonneg.mpr (hs.trans hv)
  linear_combination (w-t)*hv + (v-s)*hw

theorem opposite {k a b t s w v X Y : ℝ} (hk : 0 ≤ k) (hk' : k ≤ 1)
    (ht : 0 ≤ t) (ha : t ≤ a) (hs : s ≤ b) (hw : a ≤ w) (hv : b ≤ v)
    (hx : a+t-w ≤ X) (hy : b+s-v ≤ Y) (hg : Y ≤ v-k*(b-s)) (hn : 0 ≤ Y) :
    a*b+t*s-w*v ≤ X*Y := by
  apply le_trans _ (mul_le_mul_of_nonneg_right hx hn)
  rcases le_total (a+t-w) 0 with h|h
  · exact (cross hk hk' ht ha hs hw hv).trans (mul_le_mul_of_nonpos_left hg h)
  · exact (lowlow ha hs hw hv).trans (mul_le_mul_of_nonneg_left hy h)

theorem lower {k a b t s w v r X Y : ℝ} (hk : 0 ≤ k) (hk' : k ≤ 1)
    (ht : 0 ≤ t) (ha : t ≤ a) (hz : 0 ≤ s) (hs : s ≤ b)
    (hw : a ≤ w) (hv : b ≤ v) (hr : w*v ≤ r)
    (hx : a+t-w ≤ X) (hX : X ≤ w-k*(a-t))
    (hy : b+s-v ≤ Y) (hY : Y ≤ v-k*(b-s)) :
    a*b+t*s-r ≤ X*Y := by
  apply le_trans (sub_le_sub_left hr _)
  rcases le_total 0 Y with h|h
  · exact opposite hk hk' ht ha hs hw hv hx hy hY h
  rcases le_total 0 X with g|g
  · simpa only [mul_comm b a, mul_comm s t, mul_comm v w, mul_comm Y X] using
      opposite hk hk' hz hs ha hv hw hy hx hX g
  apply le_trans _ (mul_nonneg_of_nonpos_of_nonpos g h)
  have hv' := (hz.trans hs).trans hv
  have ha' := ht.trans ha
  linear_combination v*hx + v*g + a*hv + t*(hs.trans hv)

theorem realLower (k j m p n c : ℝ) (hj : j=p+n) :
    (j-k*m*j-k*(j^2-(p-n)^2))-(j-k*c) = k*(c-m*j-4*p*n) := by
  subst j
  ring

theorem realUpper (k j m p n c : ℝ) (hj : j=p+n) :
    (j-k*c)+(j-k*m*j)-j^2-(p-n)^2 = 2*j*(1-j)-k*(c+m*j)+4*p*n := by
  subst j
  ring

theorem amgm {x y z : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (h : z^2 ≤ 4*x*y) :
    z ≤ x+y := by
  nlinarith [sq_nonneg (x-y)]

theorem homogeneous (j p s b c d e : ℝ) (hj : j=d+e) :
    c-p*j-((s-b+j)*j-(d-e)^2)=c-(p+s-b)*j-4*d*e := by
  subst j
  ring

theorem shift (z t u g : ℝ) :
    z*(u-2*g*t+g^2*z)-(t-g*z)^2=z*u-t^2 := by ring

theorem center {u v a b t s w z r X Y : ℝ}
    (hu : 0 ≤ u) (hv : 0 ≤ v)
    (ha : |t| ≤ a) (hb : |s| ≤ b) (hr : w*z ≤ r)
    (hx : |X-u*t| ≤ w-u*a) (hy : |Y-v*s| ≤ z-v*b) :
    |X*Y-u*v*(t*s)| ≤ r-u*v*(a*b) := by
  have ha' := (abs_nonneg _).trans ha
  have hu' : |u*t| ≤ u*a := by
    rw [abs_mul,abs_of_nonneg hu]
    exact mul_le_mul_of_nonneg_left ha hu
  have hv' : |v*s| ≤ v*b := by
    rw [abs_mul,abs_of_nonneg hv]
    exact mul_le_mul_of_nonneg_left hb hv
  have hw := (abs_nonneg _).trans hx
  have hm : |Y| ≤ z := by
    have h := abs_add_le (Y-v*s) (v*s)
    rw [sub_add_cancel] at h
    linarith
  have h1 := mul_le_mul hx hm (abs_nonneg _) hw
  have h2 := mul_le_mul hu' hy (abs_nonneg _) (mul_nonneg hu ha')
  rw [show X*Y-u*v*(t*s)=(X-u*t)*Y+u*t*(Y-v*s) by ring]
  apply le_trans (abs_add_le _ _)
  rw [abs_mul (X-u*t),abs_mul (u*t)]
  linear_combination h1 + h2 + hr

#print axioms center
#print axioms envelope
#print axioms upper
#print axioms both
#print axioms cross
#print axioms lowlow
#print axioms opposite
#print axioms lower
#print axioms realLower
#print axioms realUpper
#print axioms amgm
#print axioms homogeneous
#print axioms shift
end
end Cycles48

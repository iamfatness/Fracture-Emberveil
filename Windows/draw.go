package main

import (
	"embed"
	"fmt"
	"golang.org/x/image/font"
	"golang.org/x/image/font/opentype"
	"golang.org/x/image/math/fixed"
	"image"
	"image/color"
	"image/draw"
	"image/jpeg"
	"math"
	"sort"
)

//go:embed assets/*
var assets embed.FS

type Canvas struct {
	*image.RGBA
	faces map[int]font.Face
	art   []image.Image
}

var gold = color.RGBA{255, 205, 128, 255}
var ice = color.RGBA{103, 226, 245, 255}
var red = color.RGBA{255, 94, 85, 255}
var ink = color.RGBA{12, 18, 34, 255}
var white = color.RGBA{250, 248, 235, 255}

func canvas() *Canvas {
	c := &Canvas{image.NewRGBA(image.Rect(0, 0, 960, 540)), map[int]font.Face{}, nil}
	b, _ := assets.ReadFile("assets/Lato_700Bold.ttf")
	tt, _ := opentype.Parse(b)
	for _, s := range []int{13, 16, 22, 30, 54} {
		c.faces[s], _ = opentype.NewFace(tt, &opentype.FaceOptions{Size: float64(s), DPI: 72})
	}
	for _, n := range []string{"vael", "tala", "sera", "menu"} {
		f, _ := assets.Open("assets/" + n + ".jpg")
		im, _ := jpeg.Decode(f)
		c.art = append(c.art, im)
		f.Close()
	}
	return c
}
func (c *Canvas) box(x, y, w, h int, k color.RGBA) {
	if w > 0 && h > 0 {
		draw.Draw(c, image.Rect(x, y, x+w, y+h), image.NewUniform(k), image.Point{}, draw.Src)
	}
}
func (c *Canvas) circle(x, y, r int, k color.RGBA) {
	for j := -r; j <= r; j++ {
		s := int(math.Sqrt(float64(r*r - j*j)))
		c.box(x-s, y+j, s*2+1, 1, k)
	}
}
func (c *Canvas) label(x, y, s int, k color.RGBA, t string) {
	d := font.Drawer{Dst: c, Src: image.NewUniform(k), Face: c.faces[s]}
	d.Dot = fixed.P(x-d.MeasureString(t).Ceil()/2, y)
	d.DrawString(t)
}
func (c *Canvas) menu(n, h int, online bool, status string) {
	draw.Draw(c, c.Bounds(), c.art[3], image.Point{}, draw.Src)
	c.label(480, 37, 16, gold, "E M B E R V E I L     /     BASALT COURT")
	c.label(480, 96, 54, white, "FRACTURE")
	for i, v := range heroes {
		x := 155 + i*235
		k := ink
		if i == h {
			k = gold
		}
		c.box(x-4, 128, 188, 231, k)
		draw.Draw(c, image.Rect(x, 132, x+180, 292), c.art[i], image.Point{}, draw.Src)
		c.box(x, 292, 180, 63, ink)
		c.label(x+90, 318, 22, white, fmt.Sprintf("%d    %s", i+1, v.Name))
		c.label(x+90, 342, 13, gold, v.Role+"   /   "+v.Skill)
	}
	c.box(0, 382, 960, 158, ink)
	mode := "OFFLINE   /   TAB TO CHANGE SIZE"
	if online {
		mode = "ONLINE   /   O FOR OFFLINE"
	}
	c.label(480, 414, 16, ice, fmt.Sprintf("%dv%d     •     %s", n, n, mode))
	c.label(480, 449, 22, gold, "1 – 3   CHOOSE HERO      /      ENTER   PLAY")
	c.label(480, 483, 16, white, "V   Paste room link      •      F11   Fullscreen      •      Esc   Back or exit")
	c.label(480, 520, 16, ice, status)
}
func (c *Canvas) game(r Packet, a float64) {
	w := r.W
	p := w.Players[r.ID]
	u, v := math.Cos(a), math.Sin(a)
	for y := 0; y < 540; y++ {
		l := byte(y * 150 / 270)
		k := color.RGBA{21 + l, 24 + l/2, 55 + l/5, 255}
		if y >= 270 {
			l = byte((540 - y) / 6)
			k = color.RGBA{19 + l, 22 + l, 35 + l, 255}
		}
		c.box(0, y, 960, 1, k)
	}
	for i := 0; i < 48; i++ {
		b := float64(i)*math.Pi/24 - a
		if math.Cos(b) < .5 {
			continue
		}
		x := 480 + int(470*math.Tan(b))
		if i%24 == 0 {
			c.circle(x, 93, 53, gold)
			c.circle(x, 93, 50, ink)
		}
		h := 85 + int(42*math.Sin(float64(i)*19))
		c.box(x-30, 270-h, 60, h, ink)
		c.box(x-4, 235-h, 8, 36, ink)
	}
	var depth [960]float64
	for x := 0; x < 960; x++ {
		s := float64(x-480) / 470
		dx, dy := u-s*v, v+s*u
		d := ray(p.X, p.Y, dx, dy)
		depth[x] = d
		bx, by := p.X+d*dx, p.Y+d*dy
		t := bx
		l := byte(88 - d*1.7)
		if math.Abs(bx-math.Round(bx)) < .001 {
			t = by
			l -= 14
		}
		h := int(667 / d)
		top := 270 - 2*h
		if math.Abs(bx) > 11.98 || math.Abs(by) > 8.98 {
			top = 270 - h
		}
		if math.Abs(t-math.Round(t)) < .018 {
			l -= 22
		}
		c.box(x, top, 1, 270+h-top, color.RGBA{l - 13, l, l + 23, 255})
		c.box(x, top, 1, max(1, h/45), gold)
		for j := -2; j < 2; j++ {
			c.box(x, 270+j*h/2, 1, 1, ink)
		}
		c.box(x, 270+h-h/18, 1, max(1, h/54), gold)
	}
	project := func(x, y float64) (int, float64) {
		d := (x-p.X)*u + (y-p.Y)*v
		if d < .1 {
			return -1, d
		}
		return 480 + int(470*((y-p.Y)*u-(x-p.X)*v)/d), d
	}
	for j := 0; j < 540; j++ {
		b := float64(j) * math.Pi / 270
		x, d := project(2.6*math.Cos(b), 2.6*math.Sin(b))
		if x >= 0 && x < 960 && d < depth[x] {
			c.box(x, 270+int(654/d), int(19/d)+1, int(24/d)+1, gold)
		}
	}
	qs := append([]Player(nil), w.Players...)
	sort.Slice(qs, func(i, j int) bool { return p.dist(&qs[i]) > p.dist(&qs[j]) })
	for _, q := range qs {
		x, d := project(q.X, q.Y)
		if q.Dead > 0 || x < 0 || x >= 960 || d > depth[x]+.15 {
			continue
		}
		k := red
		if q.Team == p.Team {
			k = ice
		}
		s := min(170, int(147/d))
		if s < 2 {
			continue
		}
		leg := int(math.Sin(w.Time*8+float64(q.Slot)) * float64(s) * .22)
		for _, j := range []int{-1, 1} {
			c.box(x+j*s/2-s/4, 270+s*2, s/2, s*2+leg*j, ink)
			c.circle(x+j*s, 270+s/2, s/2, k)
		}
		c.box(x-s, 270, 2*s, 2*s, k)
		c.box(x-s+3, 273, 2*s-6, 2*s-6, ink)
		c.circle(x, 270-s/3, s*2/3, ink)
		c.box(x-s/2, 270-s/3, s, max(2, s/10), gold)
		if q.H == 0 {
			c.box(x-s, 270+s/3, s, s*2, gold)
			c.box(x-s+3, 270+s/3+3, s-6, 2*s-6, ink)
		}
		if q.Active > 0 {
			c.circle(x, 270+s, s/3, gold)
		}
		if q.Flash > 0 {
			c.circle(x+s, 270+s/2, s/3, white)
		}
		y := max(96, 260-s)
		c.box(x-39, y, 78, 5, ink)
		c.box(x-39, y, int(q.HP*78/heroes[q.H].HP), 5, k)
		c.label(x, y-6, 13, k, heroes[q.H].Name)
	}
	h := heroes[p.H]
	k := []color.RGBA{gold, red, ice}[p.H]
	for j := 0; j < 12; j++ {
		b := float64(j)*math.Pi/6 + w.Time
		c.circle(704+int(57*math.Cos(b)), 448+int(57*math.Sin(b)), 4, k)
	}
	c.circle(704, 448, 25, k)
	c.circle(704, 448, 16, white)
	if p.Flash > 0 {
		for j := 0; j < 225; j++ {
			c.box(480+j, 270+j*178/224, 4, 4, k)
		}
	}
	c.circle(480, 270, 3, white)
	if p.Hit > 0 {
		c.circle(480, 270, 7, gold)
	}
	c.box(300, 12, 360, 49, ink)
	c.label(480, 43, 16, gold, "DOMINION")
	c.label(362, 44, 22, ice, fmt.Sprintf("%d%%", int(w.Score[p.Team])))
	c.label(598, 44, 22, red, fmt.Sprintf("%d%%", int(w.Score[1-p.Team])))
	zone := "CAPTURE THE RING"
	if w.Zone == 3 {
		zone = "CONTESTED"
	} else if w.Zone == p.Team+1 {
		zone = "HOLDING"
	} else if w.Zone != 0 {
		zone = "ENEMY CONTROL"
	}
	c.label(480, 83, 16, white, zone)
	c.box(18, 460, 232, 65, ink)
	c.label(134, 489, 22, white, fmt.Sprintf("%s   %d HP", h.Name, int(math.Ceil(p.HP))))
	c.box(35, 503, int(198*p.HP/h.HP), 8, ice)
	skill := "READY"
	if p.CD > 0 {
		skill = fmt.Sprintf("%.1fs", p.CD)
	}
	if p.Active > 0 {
		skill = "ACTIVE"
	}
	c.box(732, 476, 213, 48, ink)
	c.label(838, 506, 16, gold, "E    "+h.Skill+"    "+skill)
	c.label(470, 514, 13, white, fmt.Sprintf("%dv%d     /     %d KO     /     %d HEALED", w.N, w.N, p.Kills, int(p.Heal)))
	if p.Dead > 0 {
		c.box(330, 245, 300, 50, ink)
		c.label(480, 277, 22, gold, fmt.Sprintf("RETURNING IN %d", int(math.Ceil(p.Dead))))
	}
}

package main

import (
	"math"
	"sort"
)

type Hero struct {
	Name, Role, Skill                   string
	HP, Speed, Power, Rate, Reach, Cool float64
}

var heroes = []Hero{{"VAEL", "TANK", "Silver Veil", 320, 3.4, 39, .56, 3.1, 7}, {"TALA", "DPS", "Ash Surge", 155, 4.7, 13, .12, 24, 4}, {"SERA", "HEALER", "Sanctuary", 180, 3.9, 17, .24, 22, 8}}

type Player struct {
	X, Y, A, HP, Dead, CD, Active, Delay, Flash, Hit, Heal float64
	H, Team, Slot, Kills                                   int
	Human                                                  bool
}
type World struct {
	N, Win, Zone int
	Score        [2]float64
	Players      []Player
	Time         float64
}
type Input struct {
	A     float64 `json:"a"`
	F     float64 `json:"f"`
	R     float64 `json:"r"`
	Fire  bool    `json:"fire"`
	Skill bool    `json:"skill"`
}
type Packet struct {
	ID int
	W  World
}

var walls = [][4]float64{{-13, -10, 13, -9}, {-13, 9, 13, 10}, {-13, -9, -12, 9}, {12, -9, 13, 9}, {-7, -5.65, -5, -2.35}, {-7, 2.35, -5, 5.65}, {5, -5.65, 7, -2.35}, {5, 2.35, 7, 5.65}, {-1, -8, 1, -6}, {-1, 6, 1, 8}}

func ray(x, y, u, v float64) float64 {
	if math.Abs(u) < 1e-9 {
		u = 1e-9
	}
	if math.Abs(v) < 1e-9 {
		v = 1e-9
	}
	d := 60.
	for _, b := range walls {
		a, c := (b[0]-x)/u, (b[2]-x)/u
		e, f := (b[1]-y)/v, (b[3]-y)/v
		t := max(min(a, c), min(e, f))
		if t >= 0 && t <= min(max(a, c), max(e, f)) {
			d = min(d, t)
		}
	}
	return d
}
func free(x, y float64) bool {
	for _, b := range walls {
		if x > b[0]-.33 && x < b[2]+.33 && y > b[1]-.33 && y < b[3]+.33 {
			return false
		}
	}
	return true
}
func (p *Player) move(x, y float64) {
	if free(p.X+x, p.Y) {
		p.X += x
	}
	if free(p.X, p.Y+y) {
		p.Y += y
	}
}
func (p *Player) spawn() {
	p.X = float64(p.Team*20 - 10)
	p.Y = []float64{0, -1.6, 1.6, -.8, .8, 2}[p.Slot]
	p.A = float64(p.Team) * math.Pi
	p.HP = heroes[p.H].HP
	p.Active = 0
	p.CD = 0
	p.Dead = 0
	p.Delay = 0
}
func start(n, h int) Packet {
	w := World{N: n, Win: -1}
	for i := 0; i < 2*n; i++ {
		p := Player{Slot: i / 2, Team: i % 2, H: []int{0, 1, 2, 1, 2, 0}[i/2], Human: i == h*2}
		p.spawn()
		w.Players = append(w.Players, p)
	}
	return Packet{h * 2, w}
}
func (p *Player) dist(q *Player) float64    { return math.Hypot(q.X-p.X, q.Y-p.Y) }
func (p *Player) heal(q *Player, n float64) { v := min(n, heroes[q.H].HP-q.HP); q.HP += v; p.Heal += v }
func (w *World) bot(p *Player) Input {
	x := (float64(p.Team)*2 - 1) * 1.45
	y := []float64{0, -1.2, 1.2, -.55, .55, 1.6}[p.Slot]
	if p.H == 0 {
		x *= .4
	}
	var target *Player
	best := 100.
	for i := range w.Players {
		q := &w.Players[i]
		if q == p || q.Dead > 0 || ray(p.X, p.Y, q.X-p.X, q.Y-p.Y) < 1 {
			continue
		}
		d := p.dist(q)
		if q.Team == p.Team {
			if p.H != 2 || q.HP > .72*heroes[q.H].HP {
				continue
			}
			d -= 30
		}
		if d < best {
			best = d
			target = q
		}
	}
	a := math.Atan2(y-p.Y, x-p.X)
	if target != nil {
		a = math.Atan2(target.Y-p.Y, target.X-p.X) + .095*math.Sin(4*w.Time+float64(p.Slot*3))
		if p.H == 0 && best < 4 {
			x = target.X
			y = target.Y
		}
	}
	if math.Abs(p.X) > 7 && math.Abs(p.Y) > 2 {
		x = p.X
		y = 0
	}
	b := math.Atan2(y-p.Y, x-p.X) - a
	s := .68
	if math.Hypot(x-p.X, y-p.Y) < .43 {
		s = 0
	}
	return Input{a, s * math.Cos(b), s * math.Sin(b), target != nil, target != nil && ((p.H == 1 && math.Abs(p.X) > 6) || (p.H != 1 && p.HP < heroes[p.H].HP*.75))}
}
func (w *World) step(in Input) {
	if w.Win >= 0 {
		return
	}
	const dt = 1. / 60
	w.Time += dt
	for i := range w.Players {
		p := &w.Players[i]
		if p.Dead > 0 {
			p.Dead -= dt
			if p.Dead <= 0 {
				p.spawn()
			}
			continue
		}
		for _, v := range []*float64{&p.CD, &p.Active, &p.Delay, &p.Flash, &p.Hit} {
			*v = max(0, *v-dt)
		}
		m := in
		if !p.Human {
			m = w.bot(p)
		}
		h := heroes[p.H]
		p.A = m.A
		u, v := math.Cos(m.A), math.Sin(m.A)
		s := dt * h.Speed / max(1, math.Hypot(m.F, m.R))
		p.move(s*(m.F*u-m.R*v), s*(m.F*v+m.R*u))
		if m.Skill && p.CD == 0 {
			p.CD = h.Cool
			p.Active = []float64{2, .24, 3}[p.H]
			if p.H == 1 {
				for j := 0; j < 18; j++ {
					p.move(.18*u, .18*v)
				}
			}
		}
		if p.H == 2 && p.Active > 0 {
			for j := range w.Players {
				q := &w.Players[j]
				if q.Dead == 0 && q.Team == p.Team && p.dist(q) < 4 {
					p.heal(q, 23*dt)
				}
			}
		}
		if !m.Fire || p.Delay > 0 {
			continue
		}
		p.Delay = h.Rate
		if !p.Human {
			p.Delay *= 1.45
		}
		p.Flash = .09
		var targets []*Player
		for j := range w.Players {
			q := &w.Players[j]
			dx, dy := q.X-p.X, q.Y-p.Y
			d := p.dist(q)
			width := .45
			if p.H == 0 {
				width = d * .78
			}
			if q.Dead == 0 && d <= h.Reach && u*dx+v*dy > 0 && math.Abs(v*dx-u*dy) <= width && ray(p.X, p.Y, dx, dy) >= 1 {
				targets = append(targets, q)
			}
		}
		sort.Slice(targets, func(i, j int) bool { return p.dist(targets[i]) < p.dist(targets[j]) })
		for _, q := range targets {
			if q.Team == p.Team {
				if p.H != 2 || q.HP >= heroes[q.H].HP {
					continue
				}
				p.heal(q, 32)
			} else {
				damage := h.Power
				if q.H == 0 && q.Active > 0 {
					damage *= .25
				}
				q.HP -= damage
				if q.HP <= 0 {
					q.HP = 0
					q.Dead = 4
					q.Active = 0
					p.Kills++
				}
			}
			p.Hit = .12
			if p.H != 0 {
				break
			}
		}
	}
	w.Zone = 0
	for _, p := range w.Players {
		if p.Dead == 0 && math.Hypot(p.X, p.Y) < 2.6 {
			w.Zone |= 1 << p.Team
		}
	}
	if w.Time >= 300 && w.Score[0] != w.Score[1] {
		w.Win = 0
		if w.Score[1] > w.Score[0] {
			w.Win = 1
		}
		return
	}
	if w.Zone == 1 || w.Zone == 2 {
		t := w.Zone - 1
		w.Score[t] += dt * 3
		if w.Score[t] >= 100 {
			w.Score[t] = 100
			w.Win = t
		}
	}
}

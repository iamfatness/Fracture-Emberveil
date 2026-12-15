package main

import (
	"image/png"
	"os"
	"testing"
	"time"
)

func TestRound(t *testing.T) {
	for _, n := range []int{3, 5, 6} {
		r := start(n, 0)
		r.W.Players[0].Human = false
		for i := 0; i < 60*600 && r.W.Win < 0; i++ {
			r.W.step(Input{})
		}
		t.Log(n, r.W.Time, r.W.Score)
		if r.W.Win < 0 {
			t.Fatal("stalemate")
		}
	}
}
func TestDash(t *testing.T) {
	r := start(3, 1)
	r.W.step(Input{Skill: true})
	p := r.W.Players[2]
	if p.X < -7 || p.CD == 0 {
		t.Fail()
	}
}
func TestLink(t *testing.T) {
	s := os.Getenv("ROOM")
	if s == "" {
		t.Skip()
	}
	a, b := connect(s, 1), connect(s, 1)
	defer close(a.Done)
	defer close(b.Done)
	seen := map[int]bool{}
	timeout := time.After(35 * time.Second)
	for len(seen) < 2 {
		select {
		case <-timeout:
			t.Fatal("timeout")
		case e := <-a.Error:
			t.Fatal(e)
		case e := <-b.Error:
			t.Fatal(e)
		case f := <-a.Frames:
			if f.W.Players[2].Human && f.W.Players[3].Human {
				seen[f.ID] = true
			}
			select {
			case a.Send <- Input{F: 1}:
			default:
			}
		case f := <-b.Frames:
			if f.W.Players[2].Human && f.W.Players[3].Human {
				seen[f.ID] = true
			}
			select {
			case b.Send <- Input{F: 1}:
			default:
			}
		}
	}
	t.Log(seen)
}
func TestDraw(t *testing.T) {
	c := canvas()
	c.menu(3, 1, false, "Test")
	save(c, "menu")
	p := start(3, 1)
	for i := 0; i < 120; i++ {
		p.W.step(Input{F: 1})
	}
	c.game(p, 0)
	save(c, "play")
}
func save(c *Canvas, name string) {
	f, _ := os.Create(os.TempDir() + "/" + name + ".png")
	defer f.Close()
	png.Encode(f, c)
}

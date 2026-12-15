package main

import (
	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
	"strconv"
	"syscall"
	"unsafe"
)

func clipboard() string {
	u, k := syscall.NewLazyDLL("user32.dll"), syscall.NewLazyDLL("kernel32.dll")
	ok, _, _ := u.NewProc("OpenClipboard").Call(0)
	if ok == 0 {
		return ""
	}
	defer u.NewProc("CloseClipboard").Call()
	h, _, _ := u.NewProc("GetClipboardData").Call(13)
	if h == 0 {
		return ""
	}
	n, _, _ := k.NewProc("GlobalSize").Call(h)
	if n < 2 || n > 65536 {
		return ""
	}
	p, _, _ := k.NewProc("GlobalLock").Call(h)
	if p == 0 {
		return ""
	}
	defer k.NewProc("GlobalUnlock").Call(h)
	return syscall.UTF16ToString(unsafe.Slice((*uint16)(unsafe.Pointer(p)), n/2))
}

type Game struct {
	c            *Canvas
	frame        Packet
	h, n, t, x   int
	status, room string
	live         bool
	net          *Link
	a            float64
}

func (g *Game) leave(s string) {
	if g.net != nil {
		close(g.net.Done)
		g.net = nil
	}
	g.live = false
	g.status = s
	ebiten.SetCursorMode(ebiten.CursorModeVisible)
}
func (g *Game) enter() {
	g.live = true
	g.a = g.frame.W.Players[g.frame.ID].A
	ebiten.SetCursorMode(ebiten.CursorModeCaptured)
	g.x, _ = ebiten.CursorPosition()
}
func (g *Game) Layout(int, int) (int, int) { return 960, 540 }
func (g *Game) Draw(screen *ebiten.Image) {
	if g.live {
		g.c.game(g.frame, g.a)
	} else {
		g.c.menu(g.n, g.h, g.room != "", g.status)
	}
	screen.WritePixels(g.c.Pix)
}
func (g *Game) Update() error {
	tap := inpututil.IsKeyJustPressed
	down := ebiten.IsKeyPressed
	if tap(ebiten.KeyF11) {
		ebiten.SetFullscreen(!ebiten.IsFullscreen())
	}
	if tap(ebiten.KeyEscape) {
		if g.live || g.net != nil {
			g.leave("Left match")
			return nil
		}
		return ebiten.Termination
	}
	if g.net != nil {
		select {
		case msg := <-g.net.Error:
			g.leave(msg)
			return nil
		case f := <-g.net.Frames:
			g.frame = f
			if !g.live {
				g.enter()
			}
		default:
		}
	}
	if !g.live {
		if g.net != nil {
			return nil
		}
		for i, k := range []ebiten.Key{ebiten.Key1, ebiten.Key2, ebiten.Key3} {
			if tap(k) {
				g.h = i
			}
		}
		if tap(ebiten.KeyO) {
			g.room = ""
			g.status = "Offline practice"
		}
		if tap(ebiten.KeyTab) && g.room == "" {
			g.n = map[int]int{3: 5, 5: 6, 6: 3}[g.n]
		}
		if tap(ebiten.KeyV) {
			s := clipboard()
			if q, ok := invite(s); ok {
				g.room = s
				g.n, _ = strconv.Atoi(q.Get("n"))
				g.status = "Room ready. Choose a hero and press Enter."
			} else {
				g.status = "Copy the full private room URL, then press V."
			}
		}
		if tap(ebiten.KeyEnter) {
			if g.room == "" {
				g.frame = start(g.n, g.h)
				g.enter()
			} else {
				g.net = connect(g.room, g.h)
				g.status = "Connecting to Basalt Court..."
			}
		}
		return nil
	}
	axis := func(a, b ebiten.Key) float64 {
		v := 0.
		if down(a) {
			v++
		}
		if down(b) {
			v--
		}
		return v
	}
	x, _ := ebiten.CursorPosition()
	dx := x - g.x
	g.x = x
	if dx < 400 && dx > -400 {
		g.a += float64(dx) * .003
	}
	g.a += axis(ebiten.KeyArrowRight, ebiten.KeyArrowLeft) * .045
	m := Input{g.a, axis(ebiten.KeyW, ebiten.KeyS), axis(ebiten.KeyD, ebiten.KeyA), down(ebiten.KeySpace) || ebiten.IsMouseButtonPressed(ebiten.MouseButtonLeft), down(ebiten.KeyE)}
	if g.net == nil {
		g.frame.W.step(m)
	} else {
		g.t++
		if g.t%2 == 0 {
			select {
			case g.net.Send <- m:
			default:
			}
		}
	}
	if g.frame.W.Win >= 0 {
		message := "Defeat"
		if g.frame.W.Win == g.frame.W.Players[g.frame.ID].Team {
			message = "Victory"
		}
		g.leave(message + "   /   Enter to play again")
	}
	return nil
}
func main() {
	ebiten.SetWindowSize(1280, 720)
	ebiten.SetWindowResizingMode(ebiten.WindowResizingModeEnabled)
	ebiten.SetWindowTitle("Emberveil | Fracture   -   Windows playtest")
	if err := ebiten.RunGame(&Game{c: canvas(), n: 3, h: 1, status: "WASD move    /    Mouse aim    /    Click act    /    E ability"}); err != nil {
		panic(err)
	}
}

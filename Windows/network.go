package main

import (
	"github.com/gorilla/websocket"
	"net/http"
	"net/url"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const host = "fracture.iamfatness.us"

func invite(s string) (url.Values, bool) {
	u, e := url.Parse(strings.TrimSpace(s))
	if e != nil || u.Host != host || u.Scheme != "https" {
		return nil, false
	}
	v := u.Query()
	if !regexp.MustCompile("^[0-9a-f]{32}$").MatchString(v.Get("key")) || !regexp.MustCompile("^[-a-f0-9]{36}$").MatchString(v.Get("room")) || !regexp.MustCompile("^[356]$").MatchString(v.Get("n")) {
		return nil, false
	}
	return url.Values{"key": {v.Get("key")}, "room": {v.Get("room")}, "n": {v.Get("n")}}, true
}

type Link struct {
	Frames chan Packet
	Send   chan Input
	Done   chan struct{}
	Error  chan string
}

func connect(s string, h int) *Link {
	l := &Link{make(chan Packet, 2), make(chan Input, 1), make(chan struct{}), make(chan string, 1)}
	go func() {
		v, ok := invite(s)
		if !ok {
			l.Error <- "Invalid room link"
			return
		}
		v.Set("hero", strconv.Itoa(h))
		d := websocket.Dialer{HandshakeTimeout: 12 * time.Second, Proxy: http.ProxyFromEnvironment}
		c, _, err := d.Dial("wss://"+host+"/play?"+v.Encode(), http.Header{"Origin": {"https://" + host}})
		if err != nil {
			l.Error <- "Unable to join. Check connection and invite."
			return
		}
		defer c.Close()
		c.SetReadLimit(65536)
		stop := make(chan struct{})
		defer close(stop)
		go func() {
			for {
				select {
				case <-stop:
					return
				case <-l.Done:
					c.Close()
					return
				case m := <-l.Send:
					c.SetWriteDeadline(time.Now().Add(3 * time.Second))
					if c.WriteJSON(m) != nil {
						c.Close()
						return
					}
				}
			}
		}()
		for {
			var f Packet
			c.SetReadDeadline(time.Now().Add(12 * time.Second))
			err := c.ReadJSON(&f)
			if err != nil {
				if e, ok := err.(*websocket.CloseError); ok && strings.Contains(e.Text, "Hero taken") {
					l.Error <- "Hero taken. Choose a different hero."
				} else {
					l.Error <- "Connection closed. Press Enter to retry."
				}
				return
			}
			if f.ID < 0 || f.ID >= len(f.W.Players) {
				continue
			}
			select {
			case l.Frames <- f:
			case <-l.Done:
				return
			}
			if f.W.Win >= 0 {
				return
			}
		}
	}()
	return l
}

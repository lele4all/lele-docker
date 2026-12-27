// Store hours: a tiny LeLe Shop service that says if a store is open, in the store's own time zone.
// It needs one thing from its image besides the binary: the time zone database.
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"runtime"
	"time"
)

// version is set at build time: go build -ldflags="-X main.version=1.0.0".
var version = "dev"

const (
	opensAt  = 9
	closesAt = 18
)

// isOpen reports whether a store is open at the given local time.
func isOpen(local time.Time) bool {
	return local.Hour() >= opensAt && local.Hour() < closesAt
}

func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if err := json.NewEncoder(w).Encode(body); err != nil {
		log.Println("write response:", err)
	}
}

func main() {
	http.HandleFunc("GET /health", func(w http.ResponseWriter, _ *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok", "version": version, "arch": runtime.GOARCH})
	})

	http.HandleFunc("GET /open", func(w http.ResponseWriter, r *http.Request) {
		zone := r.URL.Query().Get("zone")
		location, err := time.LoadLocation(zone)
		if err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": err.Error()})
			return
		}
		local := time.Now().In(location)
		writeJSON(w, http.StatusOK, map[string]any{"zone": zone, "time": local.Format("15:04"), "open": isOpen(local)})
	})

	server := &http.Server{Addr: ":8080", ReadHeaderTimeout: 5 * time.Second}
	log.Printf("store-hours %s listening on port 8080", version)
	log.Fatal(server.ListenAndServe())
}

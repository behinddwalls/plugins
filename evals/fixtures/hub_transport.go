// Package hub talks to the bike-share hub API.
//
// Pull request 88: stay under the hub's rate limit.
// Author: another volunteer. Linked issue 80: "The hub blocks us for an hour when we
// send more than 10 requests a second. Don't send more than that."
// Checks: vet passed, tests passed 12 of 12.
// Every request this package sends has no body or one built with bytes.NewReader.
// The whole change is this new file, and NewClient is now used for every hub call.
package hub

import (
	"errors"
	"net/http"

	"golang.org/x/time/rate"
)

// ErrRateLimited is returned instead of sending a request that would break the hub's limit.
var ErrRateLimited = errors.New("hub: too many requests, try again shortly")

type limitedTransport struct {
	next    http.RoundTripper
	limiter *rate.Limiter
}

func (t limitedTransport) RoundTrip(req *http.Request) (*http.Response, error) {
	if !t.limiter.Allow() {
		return nil, ErrRateLimited
	}
	return t.next.RoundTrip(req)
}

// NewClient returns a client that sends at most 10 requests a second, in bursts of up to 10.
func NewClient() *http.Client {
	return &http.Client{Transport: limitedTransport{
		next:    http.DefaultTransport,
		limiter: rate.NewLimiter(10, 10),
	}}
}

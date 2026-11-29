-- Follow the first qualifying event at each step of a single fan session.
WITH first_step AS (
    SELECT sessions.session_id, sessions.game_id, sessions.device, sessions.load_band,
           MIN(events.second_in_session) AS opened
    FROM sessions
    JOIN events USING (session_id)
    WHERE events.event_name = 'menu_open'
    GROUP BY sessions.session_id
),
cart AS (
    SELECT f.*, (
        SELECT MIN(e.second_in_session) FROM events e
        WHERE e.session_id = f.session_id AND e.event_name = 'cart_add'
          AND e.second_in_session > f.opened
    ) AS added
    FROM first_step f
),
checkout AS (
    SELECT c.*, (
        SELECT MIN(e.second_in_session) FROM events e
        WHERE e.session_id = c.session_id AND e.event_name = 'checkout_start'
          AND e.second_in_session > c.added
    ) AS started
    FROM cart c
),
purchase AS (
    SELECT c.*, (
        SELECT MIN(e.second_in_session) FROM events e
        WHERE e.session_id = c.session_id AND e.event_name = 'order_completed'
          AND e.second_in_session > c.started
    ) AS ordered
    FROM checkout c
)
SELECT game_id, device, load_band,
       COUNT(*) AS menu_open, COUNT(added) AS cart_add,
       COUNT(started) AS checkout_start, COUNT(ordered) AS order_completed
FROM purchase
GROUP BY game_id, device, load_band
ORDER BY game_id, device, load_band;

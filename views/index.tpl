<!DOCTYPE html>
<html lang="sv">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{title}}</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <header class="hero">
    <p class="eyebrow">Sedan 1928</p>
    <h1>Hotel Continental</h1>
    <p class="tagline">Rum i lugn och ro &mdash; mitt i stan.</p>
  </header>

  <main>
    <section class="card booking" aria-labelledby="booking-title">
      <h2 id="booking-title">Boka din vistelse</h2>

      <form method="post" action="/">
        <div class="fields">
          <label>
            <span>Vuxna</span>
            <input type="number" name="adults" min="1" max="{{max_adults}}" value="{{form['adults']}}" required>
          </label>
          <label>
            <span>Barn under 15</span>
            <input type="number" name="children" min="0" max="{{max_children}}" value="{{form['children']}}">
          </label>
          <label>
            <span>Nätter</span>
            <input type="number" name="nights" min="1" max="{{max_nights}}" value="{{form['nights']}}" required>
          </label>
        </div>

        <label class="check">
          <input type="checkbox" name="children_get_own_room" {{'checked' if form['children_get_own_room'] else ''}}>
          <span>Barnen får eget rum</span>
        </label>

        <label class="check">
          <input type="checkbox" name="club" {{'checked' if form['club'] else ''}}>
          <span>Jag &auml;r klubbmedlem ({{club_percent}}&nbsp;% rabatt)</span>
        </label>

        <button type="submit">Visa prisf&ouml;rslag</button>
      </form>

      % if error:
        <p class="error" role="alert">{{error}}</p>
      % end
    </section>

    % if quotes:
      <section class="results" aria-labelledby="result-title">
        <h2 id="result-title">
          Prisf&ouml;rslag f&ouml;r {{guests}} {{'gäst' if guests == 1 else 'gäster'}},
          {{nights}} {{nights_label}}
        </h2>

        <div class="rooms">
          % for q in quotes:
            <article class="card room {{'best' if q.room.key == cheapest.room.key else ''}}">
              % if q.room.key == cheapest.room.key:
                <p class="badge">B&auml;st pris</p>
              % end

              <h3>{{q.room.name}}</h3>
              <p class="meta">
                {{q.room.capacity}} {{'person' if q.room.capacity == 1 else 'personer'}} per rum
                &middot; {{kr(q.room.price_per_night)}}/natt
              </p>

              % if q.rooms_needed > 1:
                <p class="note">{{q.rooms_needed}} rum beh&ouml;vs f&ouml;r s&auml;llskapet.</p>
              % end

              <dl class="price">
                <div>
                  <dt>Pris per natt</dt>
                  <dd>{{kr(q.nightly)}}</dd>
                </div>
                % if q.child_discount:
                  <div class="sub">
                    <dt>Barnrabatt (under 15)</dt>
                    <dd>&minus;{{kr(q.child_discount)}}</dd>
                  </div>
                % end
                <div>
                  <dt>Totalt {{nights}} {{nights_label}}</dt>
                  <dd>{{kr(q.subtotal)}}</dd>
                </div>
                % if q.club_discount:
                  <div class="sub">
                    <dt>Klubbrabatt ({{club_percent}}&nbsp;%)</dt>
                    <dd>&minus;{{kr(q.club_discount)}}</dd>
                  </div>
                % end
              </dl>

              <p class="total">
                <span>Att betala</span>
                <strong>{{kr(q.total)}}</strong>
              </p>
            </article>
          % end
        </div>

        <p class="disclaimer">
          Priser per rum och natt. Barn under 15 &aring;r f&aring;r {{child_percent}}&nbsp;% rabatt p&aring; sin plats.
          Klubbmedlemmar f&aring;r {{club_percent}}&nbsp;% p&aring; hela summan.
        </p>
      </section>
    % end
  </main>

  <footer>
    <p>Hotel Continental &middot; Storgatan 1 &middot; 012&ndash;345 67 89</p>
  </footer>
</body>
</html>

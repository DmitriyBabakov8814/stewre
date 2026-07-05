window.addEventListener('load', function(){

	resizeCanvas()
	function resizeCanvas() {
	  var $width = window.innerWidth;
	  var  $height = window.innerHeight;
	  var  $widthM = document.querySelector("#mn_f").offsetWidth;
	  var  $heightM = document.querySelector("#mn_f").offsetHeight;
	//   $('.globe-wrap').css({
	// 	'width': $height,
	// 	'height': $height
	//   });
	var globeWrap = document.querySelector('.globe-wrap');
	globeWrap.style.width = $height;
	globeWrap.style.height = $height;
	  var globe = planetaryjs.planet(); // Load our custom `autorotate` plugin; see below.
  
	  globe.loadPlugin(autorotate(10)); // var canvas = d3.select("#globe")
	  //     .attr("width", $width)
	  //     .attr("height", $height); 
	  // The `earth` plugin draws the oceans and the land; it's actually
	  // a combination of several separate built-in plugins.
	  //
	  // Note that we're loading a special TopoJSON file
	  // (world-110m-withlakes.json) so we can render lakes.
  
	  globe.loadPlugin(planetaryjs.plugins.earth({
		topojson: {
		  file: 'js/world-110m-withlakes.json'
		},
		oceans: {
		  fill: '#cfd9e8'
		},
		land: {
		  fill: '#848c99'
		},
		borders: {
		  stroke: '#848c99',
		  lineWidth: 0
		}
	  })); // Load our custom `lakes` plugin to draw lakes; see below.
	  // globe.loadPlugin(lakes({
	  //     fill: '#acf1dd'
	  // }));
	  // The `pings` plugin draws animated pings on the globe.
  
	  //globe.loadPlugin(planetaryjs.plugins.pings()); // The `zoom` and `drag` plugins enable
	  // manipulating the globe with the mouse.
	  // globe.loadPlugin(planetaryjs.plugins.zoom({
	  //   scaleExtent: [300, 300]
	  // }));
	  // globe.loadPlugin(planetaryjs.plugins.drag({
	  //     // Dragging the globe should pause the
	  //     // automatic rotation until we release the mouse.
	  //     onDragStart: function() {
	  //         this.plugins.autorotate.pause();
	  //     },
	  //     onDragEnd: function() {
	  //         this.plugins.autorotate.resume();
	  //     }
	  // }));
	  // Set up the globe's initial scale, offset, and rotation.
	  //globe.projection.scale(175).translate([175, 175]).rotate([0, -10, 0]);
  
	  globe.projection.scale($heightM / 2).translate([$widthM / 2, $heightM / 2]).clipAngle(90); // Every few hundred milliseconds, we'll draw another random ping.
  
	  var colors = ['#ffffff', '#949dac'];
	  setInterval(function () {
		var lat = Math.random() * 170 - 85;
		var lng = Math.random() * 360 - 180;
		var color = colors[Math.floor(Math.random() * colors.length)];
		// globe.plugins.pings.add(lng, lat, {
		//   color: color,
		//   ttl: 2000,
		//   angle: Math.random() * 10
		// });
	  }, 5);
	  var canvas = document.getElementById('globe');
	  canvas.setAttribute("width", $widthM);
	  canvas.setAttribute("height", $heightM);
	  canvas.setAttribute('style', 'width: ' + $widthM + 'px; height:' + $heightM + 'px'); // Special code to handle high-density displays (e.g. retina, some phones)
	  // In the future, Planetary.js will handle this by itself (or via a plugin).
  
	  if (window.devicePixelRatio == 2) {
		canvas.width = $widthM;
		canvas.height = $heightM;
		var context = canvas.getContext('2d');
		context.scale(1, 1);
	  } // Draw that globe!
  
  
	  globe.draw(canvas); // canvas.width = $width;
	  // canvas.height = $height;
	  //var canvas = document.getElementById('globus').attr({"width": $width, "height": $height});
	  // This plugin will automatically rotate the globe around its vertical
	  // axis a configured number of degrees every second.
  
	  function autorotate(degPerSec) {
		// Planetary.js plugins are functions that take a `planet` instance
		// as an argument...
		return function (planet) {
		  var lastTick = null;
		  var paused = false;
		  planet.plugins.autorotate = {
			pause: function pause() {
			  paused = true;
			},
			resume: function resume() {
			  paused = false;
			}
		  }; // ...and configure hooks into certain pieces of its lifecycle.
  
		  planet.onDraw(function () {
			if (paused || !lastTick) {
			  lastTick = new Date();
			} else {
			  var now = new Date();
			  var delta = now - lastTick; // This plugin uses the built-in projection (provided by D3)
			  // to rotate the globe each time we draw it.
  
			  var rotation = planet.projection.rotate();
			  rotation[0] += degPerSec * delta / 1000;
			  if (rotation[0] >= 180) rotation[0] -= 360;
			  planet.projection.rotate(rotation);
			  lastTick = now;
			}
		  });
		};
	  }
  
	  ; // This plugin takes lake data from the special
	  // TopoJSON we're loading and draws them on the map.
	  // function lakes(options) {
	  //     options = options || {};
	  //     var lakes = null;
	  //     return function(planet) {
	  //         planet.onInit(function() {
	  //             // We can access the data loaded from the TopoJSON plugin
	  //             // on its namespace on `planet.plugins`. We're loading a custom
	  //             // TopoJSON file with an object called "ne_110m_lakes".
	  //             var world = planet.plugins.topojson.world;
	  //             lakes = topojson.feature(world, world.objects.ne_110m_lakes);
	  //         });
	  //         planet.onDraw(function() {
	  //             planet.withSavedContext(function(context) {
	  //                 context.beginPath();
	  //                 planet.path.context(context)(lakes);
	  //                 context.fillStyle = options.fill || 'black';
	  //                 context.fill();
	  //             });
	  //         });
	  //     };
	  // };
	} //resizeCanvas();

});
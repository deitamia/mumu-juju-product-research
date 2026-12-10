<?php
/**
 * Sweet Pair: create the shipping zones (no rates yet; rates come after the DSers check).
 * Run on the server:  wp eval-file create_shipping_zones.php
 * Safe to run again: a zone with the same name is reused and its countries are reset.
 *
 * Zones are matched top to bottom, so Philippines must come before "Rest of Asia".
 * UK (GB) and South Korea (KR) are closed: they are removed from the countries we sell to.
 */

$eu = WC()->countries->get_european_union_countries(); // the 27 EU member states

$zones = array(
	'European Union' => array_map( fn( $c ) => array( 'code' => $c, 'type' => 'country' ), $eu ),
	'Philippines'    => array( array( 'code' => 'PH', 'type' => 'country' ) ),
	'Rest of Asia'   => array( array( 'code' => 'AS', 'type' => 'continent' ) ),
	'United States'  => array( array( 'code' => 'US', 'type' => 'country' ) ),
);

$existing = array();
foreach ( WC_Shipping_Zones::get_zones() as $z ) {
	$existing[ $z['zone_name'] ] = $z['id'];
}

$order = 0;
foreach ( $zones as $name => $locations ) {
	$zone = new WC_Shipping_Zone( $existing[ $name ] ?? null );
	$zone->set_zone_name( $name );
	$zone->set_zone_order( $order++ );
	$zone->set_locations( $locations );
	$zone->save();
	WP_CLI::log( sprintf( 'Zone %d: %s (%d locations, %d shipping methods)', $zone->get_id(), $name, count( $locations ), count( $zone->get_shipping_methods() ) ) );
}

// Sell to every country except the closed ones. Countries outside the four zones
// fall into "Locations not covered", which has no shipping method, so they cannot check out.
update_option( 'woocommerce_allowed_countries', 'all_except' );
update_option( 'woocommerce_all_except_countries', array( 'GB', 'KR' ) );
update_option( 'woocommerce_ship_to_countries', '' ); // ship to the countries we sell to

WP_CLI::success( 'Shipping zones ready. Closed: GB, KR. No rates set yet.' );

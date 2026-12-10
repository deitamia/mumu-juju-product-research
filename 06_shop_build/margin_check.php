<?php
/**
 * Mumu & Juju: read-only margin check. Selling price against supplier cost (_sp2_supplier_cost) per sellable variation.
 * Writes ~/sweetpair-build/margins.csv and prints a summary.   wp eval-file margin_check.php
 */
$ids  = get_posts( array( 'post_type' => 'product', 'post_status' => 'publish', 'fields' => 'ids', 'numberposts' => -1 ) );
$out  = array( 'sku,product,variation_id,price,cost,margin_eur,margin_pct' );
$n    = 0; $nocost = 0; $loss = 0; $thin = 0; $per = array();
$curr = array();
foreach ( $ids as $id ) {
	$p     = wc_get_product( $id );
	$items = $p->is_type( 'variable' ) ? array_map( 'wc_get_product', $p->get_children() ) : array( $p );
	$min   = null;
	foreach ( $items as $v ) {
		if ( ! $v || ( $v->is_type( 'variation' ) && 'publish' !== $v->get_status() ) ) { continue; }
		$price = (float) $v->get_price();
		$raw   = get_post_meta( $v->get_id(), '_sp2_supplier_cost', true );
		if ( '' === $raw && $v->is_type( 'variation' ) ) { $raw = ''; }
		$n++;
		if ( '' === $raw || ! is_numeric( $raw ) ) { $nocost++; $curr[ (string) $raw ] = 1; $out[] = implode( ',', array( $p->get_sku(), '"' . $p->get_name() . '"', $v->get_id(), $price, 'none', '', '' ) ); continue; }
		$cost = (float) $raw;
		$m    = $price - $cost;
		$pct  = $price > 0 ? round( 100 * $m / $price ) : 0;
		if ( $m <= 0 ) { $loss++; }
		elseif ( $pct < 30 ) { $thin++; }
		$min = null === $min ? $m : min( $min, $m );
		$out[] = implode( ',', array( $p->get_sku(), '"' . $p->get_name() . '"', $v->get_id(), $price, $cost, round( $m, 2 ), $pct ) );
	}
	$per[ $p->get_sku() ] = $min;
}
file_put_contents( getenv( 'HOME' ) . '/sweetpair-build/margins.csv', implode( "\n", $out ) );
WP_CLI::log( "products: " . count( $ids ) . " | sellable items checked: $n | without cost: $nocost | price <= cost: $loss | margin under 30%: $thin" );
asort( $per );
WP_CLI::log( 'smallest margin per product (EUR, before shipping and fees), lowest 15:' );
foreach ( array_slice( $per, 0, 15, true ) as $sku => $m ) { WP_CLI::log( "  $sku  " . ( null === $m ? 'no cost' : round( $m, 2 ) ) ); }

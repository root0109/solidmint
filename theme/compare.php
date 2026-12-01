<?php
/** Side-by-side product comparison. Server-rendered from ?ids= so the address can be shared. */
defined( 'ABSPATH' ) || exit;
$products = solidmint_compare_products();
$rows = $products ? solidmint_compare_rows( $products ) : array();
$ids = array_keys( $products );
$shop = function_exists( 'solidmint_shop_url' ) ? solidmint_shop_url() : home_url( '/' );
$explicit = isset( $_GET['ids'] ); // phpcs:ignore WordPress.Security.NonceVerification
get_header();
?>
<main id="primary" class="shop-width shop-content shop-compare" data-compare-page data-explicit="<?php echo $explicit ? '1' : '0'; ?>" data-shop-url="<?php echo esc_url( $shop ); ?>">
	<div class="shop-compare-head">
		<h1><?php esc_html_e( 'Compare products', 'solidmint' ); ?></h1>
		<?php if ( $products ) : ?>
			<div class="shop-compare-tools">
				<label class="shop-compare-diff"><input type="checkbox" id="shop-compare-diff"> <?php esc_html_e( 'Show differences only', 'solidmint' ); ?></label>
				<a href="<?php echo esc_url( $shop ); ?>"><?php esc_html_e( 'Add more products', 'solidmint' ); ?></a>
				<a href="<?php echo esc_url( add_query_arg( 'ids', '', solidmint_compare_url() ) ); ?>"><?php esc_html_e( 'Clear all', 'solidmint' ); ?></a>
			</div>
		<?php endif; ?>
	</div>
	<?php if ( ! $products ) : ?>
		<div class="shop-compare-empty">
			<p><?php esc_html_e( 'Pick two to four products with the Compare button on any product card, then come back here to see them side by side.', 'solidmint' ); ?></p>
			<p><a class="button" href="<?php echo esc_url( $shop ); ?>"><?php esc_html_e( 'Browse products', 'solidmint' ); ?></a></p>
		</div>
	<?php else : ?>
		<?php if ( 1 === count( $products ) ) : ?>
			<p class="shop-compare-note"><?php esc_html_e( 'Add at least one more product to see the differences.', 'solidmint' ); ?></p>
		<?php endif; ?>
		<div class="shop-compare-scroll" role="region" tabindex="0" aria-label="<?php esc_attr_e( 'Product comparison table', 'solidmint' ); ?>">
			<?php $col_width = array( 1 => 22, 2 => 22, 3 => 19, 4 => 16 )[ count( $products ) ]; // Standard column width in rem: 2 products get big images, 3 and 4 get smaller ones. ?>
			<table class="shop-compare-table" style="--cols: <?php echo (int) count( $products ); ?>; --col: <?php echo (int) $col_width; ?>rem">
				<thead>
					<tr>
						<td></td>
						<?php foreach ( $products as $id => $p ) : ?>
							<th scope="col" data-compare-item data-id="<?php echo esc_attr( $id ); ?>" data-title="<?php echo esc_attr( $p->get_name() ); ?>" data-url="<?php echo esc_url( $p->get_permalink() ); ?>">
								<a class="shop-compare-media" href="<?php echo esc_url( $p->get_permalink() ); ?>"><?php solidmint_render_image( $p, 'woocommerce_thumbnail' ); ?></a>
								<a class="shop-compare-name" href="<?php echo esc_url( $p->get_permalink() ); ?>"><?php echo esc_html( $p->get_name() ); ?></a>
								<?php
								$remaining = array_values( array_diff( $ids, array( $id ) ) );
								$remove_url = $remaining ? solidmint_compare_url( $remaining ) : add_query_arg( 'ids', '', solidmint_compare_url() );
								?>
								<a class="shop-compare-remove" href="<?php echo esc_url( $remove_url ); ?>"><span aria-hidden="true">×</span> <?php esc_html_e( 'Remove', 'solidmint' ); ?><span class="screen-reader-text"> <?php echo esc_html( $p->get_name() ); ?></span></a>
								<div class="shop-compare-buy">
									<?php
									global $product;
									$product = $p; // phpcs:ignore WordPress.WP.GlobalVariablesOverride
									woocommerce_template_loop_add_to_cart();
									?>
								</div>
							</th>
						<?php endforeach; ?>
					</tr>
				</thead>
				<?php foreach ( $rows as $group => $group_rows ) : ?>
					<tbody>
						<tr class="shop-compare-group"><th colspan="<?php echo (int) count( $products ) + 1; ?>" scope="colgroup"><?php echo esc_html( $group ); ?></th></tr>
						<?php foreach ( $group_rows as $label => $row ) : ?>
							<tr class="<?php echo $row['same'] ? 'is-same' : 'is-diff'; ?>">
								<th scope="row"><?php echo esc_html( $label ); ?></th>
								<?php foreach ( $products as $id => $p ) : ?>
									<td><?php echo wp_kses_post( $row['cells'][ $id ]['html'] ); ?></td>
								<?php endforeach; ?>
							</tr>
						<?php endforeach; ?>
					</tbody>
				<?php endforeach; ?>
			</table>
		</div>
	<?php endif; ?>
</main>
<?php get_footer(); ?>

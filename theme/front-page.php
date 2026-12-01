<?php
/** Front page for the active Solidmint storefront design. */
defined( 'ABSPATH' ) || exit;
require_once __DIR__ . '/inc/home.php';
get_header();
$design = SOLIDMINT_DESIGN;
$categories = solidmint_categories();
$department = isset( $_GET['department'] ) && is_string( $_GET['department'] ) ? sanitize_title( wp_unslash( $_GET['department'] ) ) : '';
$sort = isset( $_GET['catalog_sort'] ) && is_string( $_GET['catalog_sort'] ) ? sanitize_key( wp_unslash( $_GET['catalog_sort'] ) ) : 'featured';
$sort = in_array( $sort, array( 'ascending', 'descending' ), true ) ? $sort : 'featured';
$terms = array_column( $categories, null, 'slug' );
$department = isset( $terms[ $department ] ) ? $department : '';
$shelves = solidmint_home_shelves( $design, $categories, $sort, $department ? 3 : 24 );
$products = solidmint_home_spotlights( $design, $shelves );
$directory = array_filter( $categories, static function ( $term ) {
	return ! in_array( $term->slug, array( 'devotional-and-heritage', 'games-and-collectibles', 'for-the-home', 'for-the-desk-and-shelf' ), true );
} );
$directory = $directory ?: $categories;
// The home page lists departments only: top-level categories, busiest first, capped so a 50+ category store stays readable.
$top_level = array_filter( $directory, static fn( $term ) => ! $term->parent );
$directory = $top_level ?: $directory;
usort( $directory, static fn( $a, $b ) => $b->count <=> $a->count );
$directory = array_slice( $directory, 0, 8 );
$visible_shelves = $shelves;
if ( $department ) {
	$term = $terms[ $department ];
	$visible_shelves = array( $department => array( 'term' => $term, 'copy' => wp_strip_all_tags( $term->description ), 'products' => solidmint_home_catalog( $term, $sort ) ) );
} elseif ( ! $shelves && $products ) {
	$visible_shelves = array( 'collection' => array( 'term' => null, 'copy' => '', 'products' => solidmint_home_catalog( null, $sort ) ) );
}
$product_ids = array();
foreach ( $visible_shelves as $shelf ) {
	foreach ( $shelf['products'] as $item ) {
		$product_ids[ $item->get_id() ] = true;
	}
}
?>
<main id="primary" class="shop-theme-<?php echo esc_attr( $design ); ?>">
	<div class="shop-home shop-width<?php echo $products ? '' : ' without-products'; ?><?php echo $categories ? '' : ' without-categories'; ?>">
		<?php require __DIR__ . '/designs/' . $design . '.php'; ?>
		<div id="Browse" tabindex="-1">
			<?php if ( $products ) : ?>
				<form class="shop-toolbar" action="<?php echo esc_url( home_url( '/' ) . '#Browse' ); ?>" method="get">
					<label><?php esc_html_e( 'Department', 'solidmint' ); ?>
						<select name="department">
							<option value=""><?php esc_html_e( 'All departments', 'solidmint' ); ?></option>
							<?php foreach ( $categories as $term ) : ?>
								<option value="<?php echo esc_attr( $term->slug ); ?>" <?php selected( $term->slug, $department ); ?>><?php echo esc_html( $term->name ); ?></option>
							<?php endforeach; ?>
						</select>
					</label>
					<label><?php esc_html_e( 'Sort', 'solidmint' ); ?>
						<select name="catalog_sort">
							<?php foreach ( array( 'featured' => __( 'Featured', 'solidmint' ), 'ascending' => __( 'Name A–Z', 'solidmint' ), 'descending' => __( 'Name Z–A', 'solidmint' ) ) as $value => $label ) : ?>
								<option value="<?php echo esc_attr( $value ); ?>" <?php selected( $sort, $value ); ?>><?php echo esc_html( $label ); ?></option>
							<?php endforeach; ?>
						</select>
					</label>
					<button type="submit"><?php esc_html_e( 'Apply', 'solidmint' ); ?></button>
					<output><?php printf( esc_html( _n( '%s product', '%s products', count( $product_ids ), 'solidmint' ) ), esc_html( number_format_i18n( count( $product_ids ) ) ) ); ?></output>
				</form>
			<?php endif; ?>
			<?php foreach ( $visible_shelves as $key => $shelf ) : ?>
				<?php if ( $shelf['products'] ) : ?>
					<section class="shop-shelf" id="Shelf-<?php echo esc_attr( $key ); ?>" aria-labelledby="ShelfTitle-<?php echo esc_attr( $key ); ?>">
						<div class="shop-shelf-head"><div>
							<h2 id="ShelfTitle-<?php echo esc_attr( $key ); ?>"><?php echo esc_html( $shelf['term']->name ?? __( 'Explore the collection', 'solidmint' ) ); ?></h2>
							<?php if ( $shelf['copy'] ) : ?><p><?php echo esc_html( $shelf['copy'] ); ?></p><?php endif; ?>
						</div>
						<?php $url = $shelf['term'] ? get_term_link( $shelf['term'] ) : solidmint_shop_url(); ?>
						<?php if ( ! is_wp_error( $url ) ) : ?><a href="<?php echo esc_url( $url ); ?>"><?php esc_html_e( 'View all', 'solidmint' ); ?><span class="screen-reader-text"> <?php echo esc_html( $shelf['term']->name ?? '' ); ?></span></a><?php endif; ?>
						</div>
						<div class="shop-grid woocommerce"><?php solidmint_render_products( $shelf['products'] ); ?></div>
					</section>
				<?php endif; ?>
			<?php endforeach; ?>
			<?php if ( ! $product_ids ) : ?><p><?php echo esc_html( $department ? __( 'No products match this department.', 'solidmint' ) : __( 'The collection is being prepared. Please check back soon.', 'solidmint' ) ); ?></p><?php endif; ?>
		</div>
		<?php if ( is_page() && have_posts() ) : ?>
			<?php while ( have_posts() ) : the_post(); ?>
				<div class="entry-content"><?php the_content(); ?></div>
			<?php endwhile; ?>
		<?php endif; ?>
	</div>
</main>
<?php get_footer(); ?>

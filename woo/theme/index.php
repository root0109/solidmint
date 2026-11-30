<?php
/** Archive and search fallback. */
defined( 'ABSPATH' ) || exit;
get_header();
?>
<main id="primary" class="shop-width shop-content">
	<?php if ( is_search() ) : ?>
		<h1><?php echo esc_html( sprintf( __( 'Search results for %s', 'solidmint' ), get_search_query( false ) ) ); ?></h1>
	<?php elseif ( is_archive() ) : ?>
		<?php the_archive_title( '<h1>', '</h1>' ); the_archive_description( '<div class="entry-content">', '</div>' ); ?>
	<?php else : ?>
		<h1><?php echo esc_html( get_option( 'page_for_posts' ) ? get_the_title( get_option( 'page_for_posts' ) ) : __( 'Latest posts', 'solidmint' ) ); ?></h1>
	<?php endif; ?>
	<?php if ( have_posts() ) : ?>
		<div class="post-list">
			<?php while ( have_posts() ) : the_post(); ?>
				<article <?php post_class(); ?>>
					<h2><a href="<?php the_permalink(); ?>"><?php echo esc_html( get_the_title() ?: __( 'Read more', 'solidmint' ) ); ?></a></h2>
					<?php the_excerpt(); ?>
				</article>
			<?php endwhile; ?>
		</div>
		<?php the_posts_pagination(); ?>
	<?php else : ?>
		<p><?php esc_html_e( 'Nothing matched your search.', 'solidmint' ); ?></p>
		<?php solidmint_product_search(); ?>
	<?php endif; ?>
</main>
<?php get_footer(); ?>

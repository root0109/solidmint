<?php
/** WordPress pages, including the assigned cart, checkout and account pages. */
defined( 'ABSPATH' ) || exit;
get_header();
?>
<main id="primary" class="shop-width shop-content">
	<?php while ( have_posts() ) : the_post(); ?>
		<article <?php post_class(); ?>>
			<h1><?php the_title(); ?></h1>
			<div class="entry-content"><?php the_content(); wp_link_pages(); ?></div>
		</article>
		<?php if ( comments_open() || get_comments_number() ) { comments_template(); } ?>
	<?php endwhile; ?>
</main>
<?php get_footer(); ?>

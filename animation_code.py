from manim import *
import numpy as np
from scipy.stats import norm
import pandas as pd
from utils import *

class ParameterizedIso(Scene):

    h,k=0.5,0.75
    """Gives the Isoperformance Line through (h,k) animated as a function of t"""

    def construct(self):
        t = ValueTracker()
        display_t=Variable(0,"t",num_decimal_places=2)
        display_t.to_corner(UL)
        self.add(display_t)

        plane = (
            Axes(
                x_range=[0,1.1,0.2],x_length=5,
                y_range=[0,1.1,0.2],y_length=5,
                axis_config={"include_numbers" : True}
                )
        )
        labels=plane.get_axis_labels(
            Tex(r"$x=\dfrac{|FP|}{|\mathcal{N}|}$").scale(0.7),
            Tex(r"$y=\dfrac{|TP|}{|\mathcal{P}|}$").scale(0.7)
        )

        def get_isoperformance_line(axes,pnt,T):
            result = VGroup()
            line = DashedLine(
                start=plane.c2p(get_left_endpoint(plane.p2c(pnt),T)),
                end=plane.c2p(get_right_endpoint(plane.p2c(pnt),T))
            )
            dot = Dot().move_to(axes.c2p([0.5,0.75,0]))
            result.add(line,dot)
            return result
    
        iso_line = always_redraw(
            lambda: get_isoperformance_line(plane,
                pnt=plane.c2p([0.5,0.75]),
                T=t.get_value()
            )
        )

        poly = Polygon(
            plane.c2p([0,0,0]),
            plane.c2p([0,1,0]),
            plane.c2p([1,1,0]),
            plane.c2p([1,0,0])
        ,
        fill_color=RED,
        fill_opacity=0.5)




        self.add(poly)
        self.add(plane,labels)
        self.add(iso_line)
        self.play(t.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=15,rate_func=linear)
  
class PointLesserArea(Scene):
    h,k=0.5,0.75

    """Animate the area of Lesser Classifiers of (h,k) as a function of t."""

    def construct(self):
        t = ValueTracker()
        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)
        display_t.to_corner(UL)
        self.add(display_t)

        axes = (
            NumberPlane(x_range=[0,1,1],x_length=3,y_range=[0,1,1],y_length=3)

        )

        def get_lesser_region(axes, pnt, T):
            result=VGroup()
            right=get_right_endpoint(axes.p2c(pnt),T)
            left=get_left_endpoint(axes.p2c(pnt),T)
            poly=[axes.c2p(right)]
            if(right[1]==1):
                poly.append(axes.c2p([1,1,0]))
            poly.append(axes.c2p([1,0,0]))
            if(left[0]==0):
                poly.append(axes.c2p([0,0,0]))
            poly.append(axes.c2p(left))
            dot = Dot().move_to(axes.c2p([0.5,0.75,0])).set_color(YELLOW)
            result.add(Polygon(*poly).set_fill(RED,opacity=0.5),dot)
            return result
        
        x_label=Tex("x=FPR").move_to(axes.c2p(1.2,-0.2,0))
        y_label=Tex("y=TPR").move_to(axes.c2p([0,1.2,0]))
        
        lesser_area = always_redraw(
            lambda: get_lesser_region(
                axes, 
                pnt=axes.c2p([0.5,0.75,0]),
                T=t.get_value())
        )

        self.add(axes)
        self.add(lesser_area,x_label,y_label)
        self.play(t.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=15,rate_func=linear)

class AreaDistribution(Scene):
    def construct(self):
        axes = Axes(x_range=(0,1),x_length=3,
                    y_range=(0,1),y_length=3)
        t = ValueTracker()
        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)
        display_t.move_to(axes.get_top()+UP)
        self.add(display_t)


        
        
        graph=always_redraw(lambda:
            axes.plot(lambda x: area_dist(x,t.get_value()),
                                            x_range=(0,1,0.02),color=YELLOW)
            )

        x_label=Tex(r"$\text{Cost}$").move_to(axes.c2p(1.2,-0.2,0))
        y_label=Tex(r"$\text{Area}$").move_to(axes.c2p([-0.2,1.1,0]))
        func_label=Tex(r"$A_{t}(\text{Cost})$",color=YELLOW).move_to(axes.c2p([0.75,0.75,0]))
        self.add(axes,graph,x_label,y_label,func_label)
        
        self.play(t.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=15,rate_func=linear)




class ROCSurface(ThreeDScene):
    
    """ROCSurface swept out by line over a point"""

    def construct(self):

        axes = ThreeDAxes(
            x_range=(0,1), x_length=3,
            y_range=(0,1), y_length=3,
            z_range=(0,1), z_length=3)
        self.set_camera_orientation(phi=75 * DEGREES, theta=45 * DEGREES)
        self.add(axes)

        t = ValueTracker()
        display_t=Variable(0,"t",num_decimal_places=2)
        self.add_fixed_in_frame_mobjects(display_t)

        

        def get_isoperformance_line(pnt,T):
            result = VGroup()
            line = DashedLine(
                start=axes.c2p(get_left_endpoint(pnt,T,threeD=True)),
                end=axes.c2p(get_right_endpoint(pnt,T,threeD=True))
            )
            dot = Line(
                start=axes.c2p((0.5,0.75,0)),
                end=axes.c2p((0.5,0.75,1))
            )
            result.add(line,dot)
            return result
    
        iso_line = always_redraw(
            lambda: get_isoperformance_line(
                pnt=[0.5,0.75,t.get_value()],
                T=t.get_value()
            )
        )

        self.add(iso_line)
        display_t.value.add_updater(lambda x: self.add_fixed_orientation_mobjects(x),1)
        display_t.value.add_updater(lambda x: x.set_value(t.get_value()),1)
        display_t.value.add_updater(lambda x: x.move_to(axes.c2p((0,0,1.1))),1)
        display_t.add_updater(lambda x: self.add_fixed_orientation_mobjects(x),1)
        display_t.add_updater(lambda x: x.move_to(axes.c2p((0.5,0,1.1))),1)
        self.play(t.animate.set_value(1), run_time=5,rate_func=linear)

class NormalizedCost(ThreeDScene):

    """Animate Normalized Cost as a function over ROC Space"""
    def cost(self, u,v, t):
        return np.array([u,v,t*u+(1-t)*(1-v)])
    
    def construct(self):
        t=ValueTracker()
        axes = ThreeDAxes(
            x_range=(0,1),x_length=3,
            y_range=(0,1),y_length=3,
            z_range=(0,1),z_length=3
        )
        axes.move_to(1.5*RIGHT+4*UP)
        cost_plane=always_redraw(
            lambda: Surface(
            lambda u,v: axes.c2p(*self.cost(u,v,t.get_value())),
            u_range=(0,1), v_range=(0,1)
        )
        )

        x_label=Tex("x=FPR").move_to(axes.c2p(1.2,0,0.1))
        y_label=Tex("y=TPR").move_to(axes.c2p([0,1.2,0.1]))
        z_label=Tex("Cost").move_to(axes.c2p([0,0.2,1.1]))
        plane_text=Text("ROC Space",font_size=36).move_to(axes.c2p([0.5,0.5,0]))

        dot=Dot3D(axes.c2p((0,0,t.get_value())))

        self.set_camera_orientation(theta=-45 * DEGREES, phi=45 * DEGREES)
        self.move_camera(
            frame_center=np.array([1,0,1])
        )
        self.add(plane_text,dot)
        self.add(Polygon(axes.c2p((0,0,0)),axes.c2p((0,1,0)),axes.c2p((1,1,0)),axes.c2p((1,0,0)),fill_color=RED,fill_opacity=0.75))
        self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
        self.add(axes,cost_plane)
        self.play(t.animate.set_value(1), run_time=5)

class AnimatedText(Scene):
    """Need to fix Arrow..."""
    def construct(self):
        text=MathTex(
            r"Cost(x,y)",r"=",r"C_{FP}",r"|\mathcal{N}|x",r"+",r"C_{FN}",r"|\mathcal{P}|(1-y)"
        )
        self.play(Write(text))
        arrow = Arrow(
            start = text[1].get_center()+2*DOWN,
            end=text[1].get_center(),
            color=GOLD)
        #self.add(arrow)
        text[0].set_color(YELLOW)
        self.wait()
        text[0].set_color(WHITE)
        text[2].set_color(YELLOW)
        self.wait()
        text[2].set_color(WHITE)
        text[3].set_color(YELLOW)
        self.wait()
        text[3].set_color(WHITE)
        text[5].set_color(YELLOW)
        self.wait()
        text[5].set_color(WHITE)
        text[6].set_color(YELLOW)
        self.wait()

        max_cost = MathTex(
            r"\text{Cost}(1,0)",
            r"=",
            r"C_{FP}|\mathcal{N}|",
            r"+",
            r"C_{FN}|\mathcal{P}|"
        )

        max_cost.next_to(text,DOWN,buff=0.2)
        self.play(Write(max_cost))


class t_as_a_function(ThreeDScene):
    """Plot t as a function of c and p"""
    def get_t_from_uv(self,u,v):
            return np.array([u,v,u*(1-v)/(u*(1-v)+(1-u)*v)])  
    
    def construct(self):


        axes=ThreeDAxes(
            x_range=(0,1.1), x_length=3,
            y_range=(0,1.1), y_length=3,
            z_range=(0,1.1), z_length=3
        )

        plotting=Surface(
            lambda u,v: axes.c2p(*self.get_t_from_uv(u,v)),
            u_range=(0.01,0.99), v_range=(0.01,0.99),
            checkerboard_colors=[BLUE]
        )

        x_label=Tex("C").move_to(axes.c2p(1.2,0,0.1))
        y_label=Tex("p").move_to(axes.c2p([0,1.2,0.1]))
        z_label=Tex("t").move_to(axes.c2p([0,0.2,1.1]))

        self.set_camera_orientation(theta=45 * DEGREES, phi=45 * DEGREES)

        self.add(axes,plotting)
        self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
        self.wait()
        self.begin_ambient_camera_rotation(rate=-PI/2)
        self.wait(1)
        self.stop_ambient_camera_rotation()
        self.begin_ambient_camera_rotation(rate=PI/2)
        self.wait(2)
        self.stop_ambient_camera_rotation()

class PlotSurface(ThreeDScene):
    """Plot ROC surface over a point"""
    h,k=0.5,0.75
    def get_t_from_uv(self,u,v):
            return np.array([u,v,(v-self.k)/(u-self.h+v-self.k)])  
    
    def construct(self):


        axes=ThreeDAxes(
            x_range=(0,1.1), x_length=3,
            y_range=(0,1.1), y_length=3,
            z_range=(0,1.1), z_length=3
        )

        plotting_1=Surface(
            lambda u,v: axes.c2p(*self.get_t_from_uv(u,v)),
            u_range=(0,self.h-0.001), v_range=(0,self.k-0.001),
            resolution=64
        )
        plotting_2=Surface(
            lambda u,v: axes.c2p(*self.get_t_from_uv(u,v)),
            u_range=(self.h+0.001,1), v_range=(self.k+0.001,1),
            resolution=64
        )

        line=Line3D(
            start = axes.c2p((0.5,0.75,0)),
            end = axes.c2p((0.5,0.75,1))
        )

        x_label=Tex("x").move_to(axes.c2p(1.2,0,0.1))
        y_label=Tex("y").move_to(axes.c2p([-0.1,1.2,0.1]))
        z_label=Tex("t").move_to(axes.c2p([-0.1,0.2,1.1]))

        self.set_camera_orientation(theta=45 * DEGREES, phi=45 * DEGREES)

        self.add(axes,plotting_1,plotting_2,line,Dot3D( axes.c2p([0.5,0.75,0]),color=RED))
        self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
        self.begin_ambient_camera_rotation(rate=0.1)
        self.wait(6)
        self.stop_ambient_camera_rotation()


class ROCSupport(Scene):

    """Animate Supporting Line along ROC Curve"""
    
    
    def construct(self):
        s=ValueTracker()

        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)

        plane = (
            NumberPlane(x_range=[0,1],x_length=5,y_range=[0,1],y_length=5)
        )

        
        x_vals = np.array([1,0.5,0])
        y_vals = np.array([1,0.75,0])
        
        iso_line = always_redraw(
            lambda: get_isoperformance_line_from_curve(
            plane,
            roc_curve=np.array([(1,1,0),(0.5,0.75,0),(0,0,0)]),
            T=s.get_value()
            )
        )

        

        graph = plane.plot_line_graph(
            x_values=x_vals, 
            y_values=y_vals,
            line_color=WHITE,
            add_vertex_dots=False
        )

        display_t.add_updater(lambda v: v.move_to(plane.get_top()+UP))

        self.add(plane)
        self.add(graph)
        self.add(display_t,iso_line)
        self.play(s.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=15,rate_func=linear)

class ROC2Dto3D(ThreeDScene):

    """Animate the Supporting line to an ROC curve, then rotate to a 3D view and trace out the surface
    todo: Decide how to change from 2D to 3D and implement."""

    def construct(self):
        s=ValueTracker()
        axes=ThreeDAxes(
            x_range=(0,1,0.2),x_length=3,
            y_range=(0,1,0.2),y_length=3,
            z_range=(0,1,0.2),z_length=3
        )

        axes.move_to(DOWN)

        roc_curve=pd.DataFrame({"fpr":[1,0.5,0],"tpr":[1,0.75,0]})

        iso_line_2D=always_redraw(
            lambda: get_isoperformance_line_from_curve(
                axes,
                roc_curve,
                T=s.get_value(),
                threeD=False)
        )

        iso_line_3D=always_redraw(
            lambda: get_isoperformance_line_from_curve(
                axes,
                roc_curve,
                T=s.get_value(),
                threeD=True
            )
        )

        x_label=Tex("x").move_to(axes.c2p(1.2,0,0.1))
        y_label=Tex("y").move_to(axes.c2p([0,1.2,0.1]))
        z_label=Tex("t").move_to(axes.c2p([0,0.1,1.2]))

        graph = axes.plot_line_graph(
                    x_values=roc_curve["fpr"], 
                    y_values=roc_curve["tpr"],
                    line_color=WHITE,
                    add_vertex_dots=True
                    )
        

        poly = Polygon(
                    axes.c2p([0,0,0]),
                    axes.c2p([0,1,0]),
                    axes.c2p([1,1,0]),
                    axes.c2p([1,0,0])
                ,
                fill_color=RED,
                fill_opacity=0.5)

        self.add(poly)
        self.add(graph)
        self.add(iso_line_2D)
        self.add_fixed_orientation_mobjects(x_label,y_label)

        self.camera.set_focal_distance(10000)

        self.set_camera_orientation(theta=-90 * DEGREES, phi=0 * DEGREES)
        
        self.play(s.animate.set_value(1), run_time=5,rate_func=linear)

        self.wait()

        phi, theta, focal_distance, gamma, distance_to_origin=self.camera.get_value_trackers()

        self.play(theta.animate.set_value(45*DEGREES),phi.animate.set_value(45*DEGREES), run_time=3)

        self.play(FadeIn(axes),run_time=1)
        self.add_fixed_orientation_mobjects(z_label)
        self.wait()

        self.remove(iso_line_2D)

        s.set_value(0)

        self.add(iso_line_3D)

        self.wait()



        self.play(s.animate.set_value(1), run_time=5)
        

class TriSurface(ThreeDScene):
    """PLot and show surface associated to triangular domains."""
    def construct(self):

        s=ValueTracker()

        roc_curve=np.array(
            [
                [1,1,0],
                [0.5,0.75,0],
                [0,0,0]
            ]
        )

        x_vals = np.array([1,0.5,0])
        y_vals = np.array([1,0.75,0])



        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)

        axes = ThreeDAxes(
            x_range=[0,1], x_length=3,
            y_range=[0,1], y_length=3,
            z_range=[0,1], z_length=3
        )

        axes.move_to(DOWN)

        def get_isoperformance_line3d(axes,roc_curve,t):
            pnt=get_best_pnt(roc_curve,t,threeD=True)
            result = VGroup()
            left = axes.c2p(get_left_endpoint(pnt,t,threeD=True))
            right = axes.c2p(get_right_endpoint(pnt,t,threeD=True))
            line = Line3D(
                start=right,
                end=left,
                color=RED,
                thickness=0.05
            )
            left_dot = Dot3D(color=BLUE,radius=0.1).move_to(left)
            right_dot = Dot3D(color=BLUE,radius=0.1).move_to(right)
            result.add(line,left_dot,right_dot)
            return result
    

        result=VGroup()

        triangles=get_triangles_from_curve(roc_curve,0,1)

        for triangle in triangles:
            divided = subdivide_tri(*triangle)
            for subtriangle in divided:
                result.add(Surface(
                    lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                    u_range=(0,1),v_range=(0,1),checkerboard_colors=[BLUE]
                ))

        iso_line = always_redraw(
            lambda: get_isoperformance_line3d(
                axes,
                roc_curve=roc_curve,
                t=s.get_value()
            )
        )

        x_label=Tex("x").move_to(axes.c2p(1.2,0,0.1))
        y_label=Tex("y").move_to(axes.c2p([0,1.2,0.1]))
        z_label=Tex("t").move_to(axes.c2p([0,0.2,1.1]))

        vsegs=get_vertical_segments(pd.DataFrame({"fpr":x_vals,"tpr":y_vals}),axes)

        self.set_camera_orientation(theta=90 * DEGREES, phi=75 * DEGREES)
        self.add(axes)
        self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
        self.wait()
        self.add(result)
        self.wait()
        self.begin_ambient_camera_rotation(rate=3*PI/10)
        self.add(vsegs)
        self.add(iso_line)
        display_t.add_updater(lambda v: v.move_to(UL))
        self.play(s.animate.set_value(1),run_time=1,rate_function=linear)
        self.stop_ambient_camera_rotation()

busi_log_roc_curve = np.array([
    #(0.0,   0.0,0),
    (0.0,   0.35,0),
    (0.02586206896551724,   0.725,0),
    (0.05172413793103448,   0.8,0),
    (0.1896551724137931,   0.875,0),
    (0.28448275862068967,   0.925,0),
    (0.7672413793103449,   1.0,0)
    #(1.0,   1.0,0)
]
)

busi_forest_roc_curve = np.array([
    (0.0,   0.375,0),
    (0.02586206896551724,   0.675,0),
    (0.08620689655172414,   0.825,0),
    (0.2413793103448276,   0.95,0),
    (0.31896551724137934,   0.975,0),
    (0.75,   1.0,0)
]
)

busi_naive_roc_curve = np.array([
    #0.0   0.0
    (0.0,   0.225,0),
    (0.008620689655172414,   0.375,0),
    (0.02586206896551724,   0.475,0),
    (0.04310344827586207,   0.55,0),
    (0.06896551724137931,  0.625,0),
    (0.12931034482758622,   0.775,0),
    (0.16379310344827586,   0.8,0),
    (0.41379310344827586,   0.925,0),
    (0.5775862068965517,   1.0,0)
    #1.0   1.0
]
)



roc_curve=np.array([
            [1,1,0],
            [0.5,0.75,0],
            [0,0,0]
        ]
        )

class cost_vs_area(Scene):
    def construct(self):
        vt = ValueTracker(0)

        log_label=Text("Logistic",color=BLUE)
        naive_label=Text("Naive",color=RED)
        forest_label=Text("Forest", color=GREEN)

        legend = VGroup(log_label,naive_label,forest_label).arrange(UP)
    
        cost_axes=Axes(
            x_range=(0,1), x_length=3,
            y_range=(0,0.5), y_length=3
        )

        area_axes=Axes(
            x_range=(0,1), x_length=3,
            y_range=(0.5,1), y_length=3
        )

        VGroup(cost_axes,area_axes,legend).arrange(buff=1)

        busi_log_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: roc_cost(busi_log_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=BLUE
            )     
        )

        busi_log_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: roc_area(busi_log_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=BLUE
            )
        )

        busi_log_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),roc_cost(busi_log_roc_curve,vt.get_value()),0),color=BLUE))
        busi_log_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),roc_area(busi_log_roc_curve,vt.get_value()),0),color=BLUE))

        busi_log = VGroup(busi_log_cost_plot, busi_log_area_plot,busi_log_cost_pnt,busi_log_area_pnt)

        busi_naive_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: roc_cost(busi_naive_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=RED
            )     
        )

        busi_naive_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: roc_area(busi_naive_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=RED
            )
        )

        busi_naive_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),roc_cost(busi_naive_roc_curve,vt.get_value()),0),color=RED))
        busi_naive_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),roc_area(busi_naive_roc_curve,vt.get_value()),0),color=RED))

        busi_naive = VGroup(busi_naive_cost_plot, busi_naive_area_plot,busi_naive_cost_pnt,busi_naive_area_pnt)

        busi_forest_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: roc_cost(busi_forest_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=GREEN
            )     
        )

        busi_forest_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: roc_area(busi_forest_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=GREEN
            )
        )

        busi_forest_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),roc_cost(busi_forest_roc_curve,vt.get_value()),0),color=GREEN))
        busi_forest_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),roc_area(busi_forest_roc_curve,vt.get_value()),0),color=GREEN))

        busi_forest = VGroup(busi_forest_cost_plot, busi_forest_area_plot,busi_forest_cost_pnt,busi_forest_area_pnt)


        base_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: roc_cost(np.array([[1,1,0],[0,0,0]]),x),
            x_range=(0,vt.get_value(),0.01),
            color=YELLOW
        ))

        base_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: roc_area(
                np.array([[1,1,0],[0,0,0]]),
                x),
            x_range=(0,vt.get_value(),0.01),
            color=YELLOW
        ))

        base=VGroup(base_area_plot,base_cost_plot)

        #text labels
        cost_x_label=Tex("t").move_to(cost_axes.c2p(1,-0.1,0))
        cost_y_label=Tex(r"\text{Cost}").move_to(cost_axes.c2p([-0.2,0.5,0]))
        area_x_label=Tex("t").move_to(area_axes.c2p([1,0.4,0]))
        area_y_label=Tex(r"\text{Area}").move_to(area_axes.c2p([-0.2,1,0]))


        #Add plots
        self.add(cost_axes, area_axes,busi_log,busi_naive,busi_forest,base)
        self.add(cost_x_label,cost_y_label,area_x_label,area_y_label,legend)
        self.wait()

        #Animate tracker
        self.play(vt.animate.set_value(1), run_time=5)
        self.wait()

class BaseNormalCostArea(Scene):
    """Plots Baseline Normalized Cost and Area for ROC Curves"""
    def construct(self):
        vt = ValueTracker(0)

        log_label=Text("Logistic",color=BLUE)
        naive_label=Text("Naive",color=RED)
        forest_label=Text("Forest", color=GREEN)

        legend = VGroup(log_label,naive_label,forest_label).arrange(UP)
    
        cost_axes=Axes(
            x_range=(0,1), x_length=3,
            y_range=(0,1), y_length=3
        )

        area_axes=Axes(
            x_range=(0,1), x_length=3,
            y_range=(0,1), y_length=3
        )

        VGroup(cost_axes,area_axes,legend).arrange(buff=1)

        busi_log_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: base_normal_cost(busi_log_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=BLUE
            )     
        )

        busi_log_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: base_normal_area(busi_log_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=BLUE
            )
        )

        busi_log_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),base_normal_cost(busi_log_roc_curve,vt.get_value()),0),color=BLUE))
        busi_log_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),base_normal_area(busi_log_roc_curve,vt.get_value()),0),color=BLUE))

        busi_log = VGroup(busi_log_cost_plot, busi_log_area_plot,busi_log_cost_pnt,busi_log_area_pnt)

        busi_naive_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: base_normal_cost(busi_naive_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=RED
            )     
        )

        busi_naive_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: base_normal_area(busi_naive_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=RED
            )
        )

        busi_naive_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),base_normal_cost(busi_naive_roc_curve,vt.get_value()),0),color=RED))
        busi_naive_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),base_normal_area(busi_naive_roc_curve,vt.get_value()),0),color=RED))

        busi_naive = VGroup(busi_naive_cost_plot, busi_naive_area_plot,busi_naive_cost_pnt,busi_naive_area_pnt)

        busi_forest_cost_plot = always_redraw(lambda: cost_axes.plot(
            lambda x: base_normal_cost(busi_forest_roc_curve,x),
            x_range=(0,vt.get_value(),0.01),
            color=GREEN
            )     
        )

        busi_forest_area_plot = always_redraw(lambda: area_axes.plot(
            lambda x: base_normal_area(busi_forest_roc_curve, x),
            x_range=(0,vt.get_value(),0.01),
            color=GREEN
            )
        )

        busi_forest_cost_pnt = always_redraw(lambda: Dot( cost_axes.c2p(vt.get_value(),base_normal_cost(busi_forest_roc_curve,vt.get_value()),0),color=GREEN))
        busi_forest_area_pnt = always_redraw(lambda: Dot( area_axes.c2p(vt.get_value(),base_normal_area(busi_forest_roc_curve,vt.get_value()),0),color=GREEN))

        busi_forest = VGroup(busi_forest_cost_plot, busi_forest_area_plot,busi_forest_cost_pnt,busi_forest_area_pnt)

        #text labels
        cost_x_label=Tex("t").move_to(cost_axes.c2p(1,-0.1,0))
        cost_y_label=Tex(r"\text{Cost}").move_to(cost_axes.c2p([-0.2,1,0]))
        area_x_label=Tex("t").move_to(area_axes.c2p([1,-0.1,0]))
        area_y_label=Tex(r"\text{Area}").move_to(area_axes.c2p([-0.2,1,0]))


        #Add plots
        self.add(cost_axes, area_axes,busi_log,busi_naive,busi_forest)
        self.add(cost_x_label,cost_y_label,area_x_label,area_y_label,legend)
        self.wait()

        #Animate tracker
        self.play(vt.animate.set_value(1), run_time=5)
        self.wait()

class BinormalROC(Scene):

    """Plots ROC curve based on Threeshold"""

    ##Needs Axes labels and curve fills!
    def construct(self):
        m_N,s_N=-1,1
        m_P,s_P=1,1

        x_lower,x_upper = -4,4

        vt = ValueTracker(x_lower)

        neg_ax = Axes(x_range=[x_lower,x_upper, 1],
                      y_range=[-0.05, 0.75,0.25],
                      tips = False,
                      axis_config = {'include_numbers': True})
        
        pos_ax = Axes(x_range=[x_lower,x_upper,1],
                      y_range=[-0.05,0.75,0.25],
                      tips=False,
                      axis_config = {"include_numbers":True}
                      )
        
        normals=VGroup(neg_ax,pos_ax).arrange(UP,buff=1).scale_to_fit_height(6) #stack normal axes

        roc_ax = Axes(x_range=[0,1],x_length=3,y_range=[0,1],y_length=3, tips=False)

        VGroup(normals,roc_ax).arrange(buff=1) #place ROC spac to the right

        neg_partial_plot = always_redraw(lambda: neg_ax.plot(lambda x: norm.pdf(x,m_N,s_N),
                                                             x_range=[x_lower,vt.get_value()],
                                                             color=BLUE)
                                                             )
        pos_partial_plot = always_redraw(lambda: pos_ax.plot(lambda x: norm.pdf(x,m_P,s_P),
                                                             x_range=[x_lower,vt.get_value()],
                                                             color=RED)
                                                             )
        
        threshold_line = always_redraw(lambda: DashedLine(color=WHITE,
                                                          start=pos_ax.c2p(vt.get_value(),0.75),
                                                          end=neg_ax.c2p(vt.get_value(),0)
                                                          )
                                        )
        
        bin_roc_curve=always_redraw(lambda:
            roc_ax.plot_parametric_curve(
                lambda t:
            binormal(t,m_N,s_N,m_P,s_P),t_range=(-4,vt.get_value(),0.01)
            ).set_color(YELLOW)
        )

        self.add(pos_ax,neg_ax, pos_partial_plot,neg_partial_plot,threshold_line,roc_ax, bin_roc_curve)
        self.wait()

        self.play(vt.animate.set_value(x_upper), run_time=15)
        self.wait()

class ParameterizingCostParameter(Scene):
    """Experimental animation showing how variation in cost and class imbalances
    induce variation in the isoperformance line and in turn the area of lesser classifiers."""
    def get_t_from_uv(self,u,v):
        """Calculate the cost parameter t from coordinates of fractions:
        Arguments:
        - u: the positive class fraction |P|/(|P|+|N|)
        - v: the false positive cost fraction C_{FP}/(C_{FP}+C_{FN})
        """
        return u*(1-v)/(u*(1-v)+(1-u)*v)
    
    def sin_pnt_path(self,t):
        return (t,(np.sin(10*np.pi*t)+1)/2)

    def circ_pnt_path(self,t):
        return (np.cos(2*np.pi*t)/8+0.5,np.sin(2*np.pi*t)/8+0.5)
    
    def construct(self):
        cp_plane=Axes(
            x_range=[0,1,0.2], x_length=3,
            y_range=[0,1,0.2], y_length=3,
            tips=True,
            axis_config={"include_numbers":True}
            )
        roc_plane=Axes(
            x_range=[0,1,0.2], x_length=3,
            y_range=[0,1,0.2], y_length=3,
            tips=True,
            axis_config={"include_numbers":True}
            )
        area_axes=Axes(
            x_range=[0,1,0.2], x_length=3,
            y_range=[0,1,0.2],y_length=3,
            tips=True,
            axis_config={"include_numbers": True}
        )

        VGroup(cp_plane,roc_plane,area_axes).arrange(buff=1)

        roc_pnt=Dot(roc_plane.c2p(0.5,0.75))


        vt=ValueTracker(0)

        cp_pnt=always_redraw(
            lambda: Dot(cp_plane.c2p(self.circ_pnt_path(vt.get_value())),color=YELLOW)
        )

        cp_circ=cp_plane.plot_parametric_curve(
            lambda t:
            self.circ_pnt_path(t)
        )

        iso_line=always_redraw(
            lambda: DashedLine(
                            start=roc_plane.c2p(
                                get_left_endpoint(
                                    (0.5,0.75),
                                    self.get_t_from_uv(u=cp_plane.p2c(cp_pnt.get_center())[0], v=cp_plane.p2c(cp_pnt.get_center())[1])
                                    )
                                    ),
                            end=roc_plane.c2p(
                                get_right_endpoint(
                                    (0.5,0.75),
                                    self.get_t_from_uv(u=cp_plane.p2c(cp_pnt.get_center())[0],v=cp_plane.p2c(cp_pnt.get_center())[1])))
                        )
        )

        lesser_area = always_redraw(
            lambda: Dot(area_axes.c2p([vt.get_value(),area_dist(cost(pnt=(0.5,0.75),T=self.get_t_from_uv(u=cp_plane.p2c(cp_pnt.get_center())[0], v=cp_plane.p2c(cp_pnt.get_center())[1])),t=self.get_t_from_uv(u=cp_plane.p2c(cp_pnt.get_center())[0], v=cp_plane.p2c(cp_pnt.get_center())[1])),0]), color=RED)
        )

        area_curve=TracedPath(lesser_area.get_center,stroke_color=RED)

        roc_x_label=Tex("x").move_to(roc_plane.c2p(1.1,0,0))
        roc_y_label=Tex("y").move_to(roc_plane.c2p([0,1.1,0]))
        cp_x_label=Tex("c").move_to(cp_plane.c2p([1.1,0,0]))
        cp_y_label=Tex("p").move_to(cp_plane.c2p([0,1.1,0]))
        area_x_label=Tex("T").move_to(area_axes.c2p([1.1,0,0]))
        area_y_label=Tex("Area").move_to(area_axes.c2p(0,1.1,0))
                    

        result=VGroup(iso_line,cp_pnt,cp_circ,roc_pnt,cp_plane,roc_plane,area_axes,area_curve,roc_x_label,roc_y_label,cp_x_label,cp_y_label,area_x_label,area_y_label,lesser_area)

        self.add(result)
        self.play(vt.animate.set_value(1), run_time=15)
        

class AlternativeParameterization(Scene):
    """Animation showing how variability in cost and class ratios impact isoperformance lines."""
    def get_t_from_ratios(self,cost_ratio, class_ratio):
        return cost_ratio/(cost_ratio+class_ratio)

    def circ_pnt_path(self,t):
            return (np.cos(2*np.pi*t)/2+1,np.sin(2*np.pi*t)/2+1)

    def construct(self):

        ratio_plane=Axes(
            x_range=(0,3,1),x_length=3,
            y_range=(0,3,1),y_length=3,
            axis_config={"include_numbers": True}
            )
    
        roc_plane=Axes(
            x_range=[0,1,0.2], x_length=3,
            y_range=[0,1,0.2], y_length=3,
            tips=True,
            axis_config={"include_numbers":True}
            )
        area_axes=Axes(
            x_range=[0,1,0.2], x_length=3,
            y_range=[0,1,0.2],y_length=3,
            tips=True,
            axis_config={"include_numbers": True}
        )

        VGroup(ratio_plane,roc_plane,area_axes).arrange(buff=0.75)

        roc_pnt=Dot(roc_plane.c2p(0.5,0.75))


        vt=ValueTracker(0)

        ratio_pnt=always_redraw(
            lambda: Dot(ratio_plane.c2p(self.circ_pnt_path(vt.get_value())),color=YELLOW)
        )

        ratio_circ=ratio_plane.plot_parametric_curve(
            lambda t:
            self.circ_pnt_path(t)
        )

        iso_line=always_redraw(
            lambda: DashedLine(
                            start=roc_plane.c2p(
                                get_left_endpoint(
                                    (0.5,0.75),
                                    self.get_t_from_ratios(
                                        ratio_plane.p2c(ratio_pnt.get_center())[0], 
                                        ratio_plane.p2c(ratio_pnt.get_center())[1]
                                        )
                                  )
                                    ),
                            end=roc_plane.c2p(
                                get_right_endpoint(
                                    (0.5,0.75),
                                    self.get_t_from_ratios(cost_ratio=ratio_plane.p2c(ratio_pnt.get_center())[0],class_ratio=ratio_plane.p2c(ratio_pnt.get_center())[1])))
                        )
        )

        lesser_area = always_redraw(
            lambda: Dot(area_axes.c2p([vt.get_value(),area_dist(cost(pnt=(0.5,0.75),T=self.get_t_from_ratios(cost_ratio=ratio_plane.p2c(ratio_pnt.get_center())[0], class_ratio=ratio_plane.p2c(ratio_pnt.get_center())[1])),t=self.get_t_from_ratios(cost_ratio=ratio_plane.p2c(ratio_pnt.get_center())[0], class_ratio=ratio_plane.p2c(ratio_pnt.get_center())[1])),0]), color=RED)
        )

        area_curve=TracedPath(lesser_area.get_center,stroke_color=RED)

        roc_x_label=Tex("x").move_to(roc_plane.c2p(1.1,0,0))
        roc_y_label=Tex("y").move_to(roc_plane.c2p([0,1.1,0]))
        ratio_x_label=Tex("cost ratio").move_to(ratio_plane.c2p([1.5,-1,0]))
        ratio_y_label=Tex("class ratio").rotate(PI/2).move_to(ratio_plane.c2p([-1,1.5,0]))
        area_x_label=Tex("T").move_to(area_axes.c2p([1.1,0,0]))
        area_y_label=Tex("Area").move_to(area_axes.c2p(0,1.1,0))
                    

        result=VGroup(iso_line,ratio_pnt,ratio_circ,roc_pnt,ratio_plane,roc_plane,area_axes,area_curve,roc_x_label,roc_y_label,ratio_x_label,ratio_y_label,area_x_label,area_y_label,lesser_area)

        self.add(result)
        self.play(vt.animate.set_value(1), run_time=15)
        
    
    

        

class ConfusionMatrix(Scene):
    def construct(self):
        table = MathTable(
            [[r"|\text{TP}|",r"|\text{FN}"],
             [r"|\text{FP}|",r"|\text{TN}"]]
        )
        self.add(table)

        data = MathTable(
            [[tp.get_value(),fn.get_value()            ],
             [fp.get_value(),tn.get_value()]]
        )

class PartialSegment(Scene):
    def construct(self):
        alpha=0.5
        kappa=3
        P,N=1,10
        pnt=[0.01,0.8,0]
        trk=ValueTracker()
        plane = (
            Axes(x_range=[0,get_feasible_x_max(alpha,kappa,P,N),get_feasible_x_max(alpha,kappa,P,N)/3],
                 x_length=5,
                 y_range=[0,1,0.2],
                 y_length=5,
                axis_config={"include_numbers" : True,"decimal_number_config" : {"num_decimal_places":1}}
            )
        )

        display_t=Variable(0,"t",num_decimal_places=2)
        display_t.move_to(plane.get_top()+UP)
        display_t.add_updater(lambda v: v.move_to(plane.get_top()+UP))
        self.add(display_t)

        def get_partial_performance_line(axes,pnt,T):
            result = VGroup()
            line = Line(
                start=plane.c2p(get_left_partial_endpoint(alpha, P,N,T,plane.p2c(pnt))),
                end=plane.c2p(get_right_partial_endpoint(alpha, kappa,P,N,T,plane.p2c(pnt)))
            )
            dot = Dot().move_to(axes.c2p([0.01,0.8,0]))
            result.add(line,dot)
            return result
    
        iso_line = always_redraw(
            lambda: get_partial_performance_line(plane,
                pnt=plane.c2p([0.01,0.8]),
                T=trk.get_value()
            )
        )

        poly = get_feasible_poly(alpha,kappa,P,N,plane)

        self.add(plane)
        self.add(poly.set_fill(opacity=0.5))
        self.wait()
        self.add(iso_line)
        self.play(trk.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=10,rate_func=linear)


class Edelson_curves(Scene):
    def construct(self):
        news_df = get_curve("NEWS")
        news2_df = get_curve("NEWS2")
        ri_df = get_curve("RI")
        axes = Axes(x_range=(0,1),x_length=5,y_range=(0,1), y_length=5)
        news_graph=axes.plot_line_graph(
            x_values=news_df["fpr"].values,
            y_values=news_df["tpr"].values,
            line_color=BLUE_B,
            add_vertex_dots=False
        )
        news2_graph=axes.plot_line_graph(
            x_values=news2_df["fpr"].values,
            y_values=news2_df["tpr"].values,
            line_color=PURPLE_D,
            add_vertex_dots=False
        )
        ri_graph=axes.plot_line_graph(
            x_values=ri_df["fpr"].values,
            y_values=ri_df["tpr"].values,
            line_color=PINK,
            add_vertex_dots=False
        )

        feasible_poly=get_feasible_poly(0.25,0.1,0.046,0.954,axes)


        self.add(axes,news_graph,news2_graph,ri_graph)
        self.wait()
        self.add(feasible_poly.set_fill(opacity=0.5))
        self.wait()

class FadeToPartial(Scene):
    def construct(self):
        news_df = get_curve("NEWS")
        axes = Axes(x_range=(0,1),x_length=5,y_range=(0,1),y_length=5)
        news_graph=axes.plot_line_graph(
            x_values=news_df["fpr"].values,
            y_values=news_df["tpr"].values,
            line_color=RED,
            add_vertex_dots=False
        )
        partial_news = partial_curve(news_df,0.25,0.1,0.046,0.954)
        partial_graph=axes.plot_line_graph(
            x_values=partial_news["fpr"],
            y_values=partial_news["tpr"],
            line_color=BLUE,
            add_vertex_dots=False
        )

        self.add(axes,news_graph)
        self.wait()
        self.play(FadeTransform(news_graph,partial_graph))

  
class PartialSurface(ThreeDScene):
    def construct(self):
        alpha=0.5
        kappa=3
        P,N=1,10
        s=ValueTracker(0)

        news_curve=partial_curve(get_curve("NEWS"),alpha,kappa,P,N)
        news2_curve=partial_curve(get_curve("NEWS2"),alpha,kappa,P,N)
        ri_curve=partial_curve(get_curve("RI"),alpha,kappa,P,N)
        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)

        axes=ThreeDAxes(x_range=[0,get_feasible_x_max(alpha,kappa,P,N),get_feasible_x_max(alpha,kappa,P,N)/3],
                 x_length=5,
                 y_range=[0,1,0.2],
                 y_length=5,
                 z_range=[0,1,0.2],
                 z_length=5,
                axis_config={"include_numbers" : True,"decimal_number_config" : {"num_decimal_places":1}}
            )

        axes.move_to(ORIGIN)

        def get_partial_performance_line3d(axes,roc_curve,alpha,kappa,P,N,t,color):
            pnt=get_best_pnt(partial_curve(roc_curve,alpha,kappa,P,N),t)
            result = VGroup()
            left = axes.c2p(get_left_partial_endpoint(alpha,P,N,t,pnt,threeD=True))
            right = axes.c2p(get_right_partial_endpoint(alpha,kappa,P,N,t,pnt,threeD=True))
            line = Line3D(
                start=right,
                end=left,
                color=color
            )
            result.add(line)
            return result

        feasible_poly=get_feasible_poly(alpha,kappa,P,N,axes)


        news_graph=axes.plot_line_graph(
            x_values=news_curve["fpr"],
            y_values=news_curve["tpr"],
            z_values=np.zeros(news_curve.shape[0]),
            line_color=BLUE_B,
            add_vertex_dots=False,
        )

        news2_graph=axes.plot_line_graph(
            x_values=news2_curve["fpr"],
            y_values=news2_curve["tpr"],
            z_values=np.zeros(news2_curve.shape[0]),
            line_color=PURPLE_D,
            add_vertex_dots=False,
        )

        ri_graph=axes.plot_line_graph(
            x_values=ri_curve["fpr"],
            y_values=ri_curve["tpr"],
            z_values=np.zeros(ri_curve.shape[0]),
            line_color=PINK,
            add_vertex_dots=False,
        )

        news_line = always_redraw(
            lambda: get_partial_performance_line3d(
                axes,
                news_curve,
                alpha,
                kappa,
                P,
                N,
                t=s.get_value(),
                color=BLUE_B
            )
        )

        news2_line = always_redraw(
            lambda: get_partial_performance_line3d(
                axes,
                news2_curve,
                alpha,
                kappa,
                P,
                N,
                t=s.get_value(),
                color=PURPLE_D
            )
        )

        ri_line = always_redraw(
            lambda: get_partial_performance_line3d(
                axes,
                ri_curve,
                alpha,
                kappa,
                P,
                N,
                t=s.get_value(),
                color=PINK
            )
        )

        lines = VGroup(news_line,news2_line,ri_line)
        graphs=VGroup(news_graph,news2_graph,ri_graph)

        self.add(axes,lines,feasible_poly.set_fill(opacity=0.5),graphs)
        self.set_camera_orientation(phi=75 * DEGREES, theta=45 * DEGREES)
        self.play(s.animate.set_value(1),display_t.tracker.animate.set_value(1), run_time=15,rate_func=linear)
        self.stop_ambient_camera_rotation()

class PartialSurfacePlot(ThreeDScene):
     """Plots the partial ROC surface over a feasible region.
     The full scene plots the feasible region, surface, 3D isoperformance line and
     vertical singularities. Then, it rotates the camera as the isoperformance line
     rises from t=0 to t=1. 
     
     todo: make t-range customizable.
     """
     def construct(self):
            alpha=0.5
            kappa=3
            P,N=1,10
            s=ValueTracker(0)

            news_curve=partial_curve(get_curve("RI"),alpha,kappa,P,N)

            display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)
            

            axes=ThreeDAxes(x_range=[0,get_feasible_x_max(alpha,kappa,P,N),get_feasible_x_max(alpha,kappa,P,N)/3],
                             x_length=5,
                             y_range=[0,1,0.2],
                             y_length=5,
                             z_range=[0,1,0.2],
                             z_length=5,
                            axis_config={"include_numbers" : True,"decimal_number_config" : {"num_decimal_places":1}}
                        )
            
            axes.move_to(ORIGIN)

            def get_partial_performance_line3d(axes,roc_curve,alpha,kappa,P,N,t,color):
                pnt=get_best_pnt(partial_curve(roc_curve,alpha,kappa,P,N),t)
                result = VGroup()
                left = axes.c2p(get_left_partial_endpoint(alpha,P,N,t,pnt,threeD=True))
                right = axes.c2p(get_right_partial_endpoint(alpha,kappa,P,N,t,pnt,threeD=True))
                line = Line3D(
                    start=right,
                    end=left,
                    color=color
                )
                result.add(line)
                return result
            
            feasible_poly=get_feasible_poly(alpha,kappa,P,N,axes)
            

            result=VGroup()
            triangles=get_triangles_from_partial_curve(news_curve,alpha,kappa,P,N,0,1,axes)
            for triangle in triangles:
                divided = subdivide_tri(*triangle)
                for subtriangle in divided:
                    result.add(Surface(
                        lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                        u_range=(0,1),v_range=(0,1),checkerboard_colors=[BLUE],resolution=32
                    ))
            
            iso_line = always_redraw(
                lambda: get_partial_performance_line3d(
                    axes,
                    roc_curve=news_curve,
                    alpha=alpha,
                    kappa=kappa,
                    P=P,
                    N=N,
                    t=s.get_value(),
                    color=YELLOW
                )
            )
            
            x_label=Tex("x").move_to(axes.c2p(1.2*get_feasible_x_max(alpha,kappa,P,N),0,0.1))
            y_label=Tex("y").move_to(axes.c2p([0,1.2,0.1]))
            z_label=Tex("t").move_to(axes.c2p([0,0.2,1.1]))
            
            vsegs=get_vertical_segments(news_curve,axes)
            
            self.set_camera_orientation(theta=90 * DEGREES, phi=75 * DEGREES)
            self.add(axes,feasible_poly.set_fill(opacity=0.5))
            self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
            self.wait()
            self.add(result)
            self.wait()
            self.begin_ambient_camera_rotation(rate=2*PI/3)
            self.add(vsegs)
            self.add(iso_line)
            display_t.add_updater(lambda v: v.move_to(UL))
            self.play(s.animate.set_value(1),run_time=3,rate_function=linear)
            self.stop_ambient_camera_rotation()


            
class PlotEdelsonPartialSurfaces(ThreeDScene):
    def construct(self):
        alpha=0.5
        kappa=3
        P,N=1,10
        s=ValueTracker(0)

        news_curve=partial_curve(get_curve("NEWS"),alpha,kappa,P,N)
        news2_curve=partial_curve(get_curve("NEWS2"),alpha,kappa,P,N)
        ri_curve=partial_curve(get_curve("RI"),alpha,kappa,P,N)


        display_t=Variable(0,"t",num_decimal_places=2).set_color(YELLOW)
            

        axes=ThreeDAxes(x_range=[0,get_feasible_x_max(alpha,kappa,P,N),get_feasible_x_max(alpha,kappa,P,N)/3],
                        x_length=5,
                        y_range=[0,1,0.2],
                        y_length=5,
                        z_range=[0,1,0.2],
                        z_length=5,
                        axis_config={"include_numbers" : True,"decimal_number_config" : {"num_decimal_places":1}}
                    )
            
        axes.move_to(ORIGIN)
            
        feasible_poly=get_feasible_poly(alpha,kappa,P,N,axes)
            

        result=VGroup()
        news_triangles=get_triangles_from_partial_curve(news_curve,alpha,kappa,P,N,0,1,axes)
        for triangle in news_triangles:
            divided = subdivide_tri(*triangle)
            for subtriangle in divided:
                result.add(Surface(
                    lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                    u_range=(0,1),v_range=(0,1),checkerboard_colors=[BLUE_C],resolution=16
                ))
        news2_triangles=get_triangles_from_partial_curve(news2_curve,alpha,kappa,P,N,0,1,axes)
        for triangle in news2_triangles:
            divided = subdivide_tri(*triangle)
            for subtriangle in divided:
                result.add(Surface(
                    lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                    u_range=(0,1),v_range=(0,1),checkerboard_colors=[PURPLE_C],resolution=16
            ))
        ri_triangles=get_triangles_from_partial_curve(ri_curve,alpha,kappa,P,N,0,1,axes)
        for triangle in ri_triangles:
            divided = subdivide_tri(*triangle)
            for subtriangle in divided:
                result.add(Surface(
                    lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                    u_range=(0,1),v_range=(0,1),checkerboard_colors=[RED_C],resolution=16
                ))
                
                
        
            
        x_label=Tex("x").move_to(axes.c2p(1.2*get_feasible_x_max(alpha,kappa,P,N),0,0.1))
        y_label=Tex("y").move_to(axes.c2p([0,1.2,0.1]))
        z_label=Tex("t").move_to(axes.c2p([0,0.2,1.1]))
        #vsegs=get_vertical_segments(news_curve,axes)
            
        self.set_camera_orientation(theta=90 * DEGREES, phi=75 * DEGREES)
        self.add(axes,feasible_poly.set_fill(opacity=0.5))
        self.add_fixed_orientation_mobjects(x_label,y_label,z_label)
        self.wait()
        self.add(result)
        self.wait()
        self.begin_ambient_camera_rotation(rate=2*PI/3)
        #self.add(vsegs)
        display_t.add_updater(lambda v: v.move_to(UL))
        self.play(s.animate.set_value(1),run_time=3,rate_function=linear)
        self.stop_ambient_camera_rotation()

        
class ExtrudeROCSurface(ThreeDScene):
    """Animate the ROC Surface (currently over a point) lifting out of ROC Space."""
    def construct(self):
        pnt = np.array((0.5,0.75,0))

        axes=ThreeDAxes(
            x_range=(0,1,0.2),x_length=3,
            y_range=(0,1,0.2),y_length=3,
            z_range=(0,1,0.2),z_length=3
        )

        def plot_surface(pnt,t_low,t_high):
            result=VGroup()
            triangles=[(pnt,np.array((0,pnt[1],0)),np.array(get_left_endpoint(pnt,t_high))),(pnt,np.array((1,pnt[1],0)),np.array(get_right_endpoint(pnt,t_high)))]
            for triangle in triangles:
                divided = subdivide_tri(*triangle,eps=0.01)
                for subtriangle in divided:
                    result.add(Surface(
                        lambda u,v: axes.c2p(roc_surface(uv_to_tri(u,v,tri=subtriangle),pivot=triangle[0])),
                        u_range=(0,1),v_range=(0,1),checkerboard_colors=[BLUE]
                    ))
            return result

        vt=ValueTracker()

        surf=always_redraw(
            lambda: plot_surface(pnt,0,vt.get_value())
        )

        self.set_camera_orientation(phi=30*DEGREES, theta=45*DEGREES)
        self.add(axes)
        self.add(surf)
        self.play(vt.animate.set_value(1), run_time=1)


            
        

        

